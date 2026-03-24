const crypto = require('crypto');
const redis = require('redis');

class ConsistentHashRingWithVNodes {
  constructor(redisNodes, virtualNodes=150) {
    this.hashSpace = Math.pow(2, 32); // 4,294,967,296 positions
    this.nodeCount = redisNodes.length;
    this.virtualNodes = virtualNodes
    
    // Store node positions and Redis clients
    this.ring = new Map();        // position -> node name
    this.nodes = new Map();       // node name -> { id, client, host, port }
    this.sortedKeys = [];         // sorted array of positions
    this.virtualNodeMap = new Map(); // node name -> [virtual positions]
    
    console.log(`[VNodeHashRing] Initializing with ${this.nodeCount} Redis nodes`);
    console.log(`[VNodeHashRing] Virtual nodes per node: ${this.virtualNodeCount}`);
    console.log(`[VNodeHashRing] Total virtual nodes: ${this.nodeCount * this.virtualNodeCount}`);
    console.log(`[VNodeHashRing] Hash space: 0 to ${this.hashSpace - 1}`);
    
    // Create Redis clients and add to ring
    redisNodes.forEach((nodeConfig, index) => {
      this.addNode(index, nodeConfig);
    });
  }

  /**
   * Hash function using SHA-256
   * Returns a position in the range [0, 2^32 - 1]
   */
  hashFunction(key) {
    const hash = crypto.createHash('sha256');
    hash.update(key);
    const hashHex = hash.digest('hex');
    
    // Take first 8 characters (32 bits) and convert to integer
    const hashInt = parseInt(hashHex.substring(0, 8), 16);
    return hashInt % this.hashSpace;
  }

  /**
   * Add a Redis node to the ring
   */
  addNode(id, nodeConfig) {
    const nodeName = `cache_node_${id}`;
    
    // Create Redis client
    const client = redis.createClient({
      socket: {
        host: nodeConfig.host,
        port: nodeConfig.port
      }
    });

    client.on('error', (err) => {
      console.error(`[VNodeHashRing] Redis error on ${nodeName}:`, err);
    });

    client.on('connect', () => {
      console.log(`[VNodeHashRing] Connected to ${nodeName} at ${nodeConfig.host}:${nodeConfig.port}`);
    });

    // Store node information
    this.nodes.set(nodeName, {
      id: id,
      name: nodeName,
      host: nodeConfig.host,
      port: nodeConfig.port,
      client: client
    });

    const virtualPositions = []

    for(let i = 0; i < this.virtualNodes; i++) {
      const virtualNodeName = `${nodeName}:vnode${i}`

      let position = this.hashFunction(virtualNodeName);

      // Handle collisions (rare but possible)
      // Simply increment position until we find an empty spot
      while(this.ring.has(position)) {
        position = (position + 1) % this.hashSpace;
      }

      this.ring.set(position, nodeName);
      virtualPositions.push(position);

      this.sortedKeys.push(position)
    }

    this.sortedKeys.sort((a, b) => a - b);
    this.virtualNodeMap.set(nodeName, virtualPositions);

    console.log(`[VNodeHashRing] Added ${nodeName} with ${virtualPositions.length} virtual nodes`);
  }

  /**
   * Remove a Redis node from the ring
   */
  async removeNode(nodeName) {
    const nodeInfo = this.nodes.get(nodeName);
    if (!nodeInfo) {
      throw new Error(`Node ${nodeName} not found`);
    }

    const virtualPositions = this.virtualNodeMap.get(nodeName);
    if(!virtualPositions) {
      throw new Error(`Virtual positions for ${nodeName} not found`);
    }

    virtualPositions.forEach(position => {
      this.ring.delete(position);
    })

    // Remove from sorted keys
    this.sortedKeys = this.sortedKeys.filter(
      pos => !virtualPositions.includes(pos)
    );

    await nodeInfo.client.quit();

    this.virtualNodeMap.delete(nodeName);
    this.nodes.delete(nodeName);

    console.log(`[VNodeHashRing] Removed ${nodeName} and its ${virtualPositions.length} virtual nodes`);
  }

  /**
   * Find the Redis node responsible for a key using binary search
   */
  getNodeForKey(key) {
    if (this.sortedKeys.length === 0) {
      throw new Error('No nodes available in ring');
    }

    // Hash the key to find its position
    const keyPosition = this.hashFunction(key);
    
    // Binary search for the first node >= keyPosition
    let left = 0;
    let right = this.sortedKeys.length;

    while (left < right) {
      const mid = Math.floor((left + right) / 2);
      if (this.sortedKeys[mid] < keyPosition) {
        left = mid + 1;
      } else {
        right = mid;
      }
    }

    // Wrap around if we reached the end
    if (left >= this.sortedKeys.length) {
      left = 0;
    }

    const virtualNodePosition = this.sortedKeys[left];

    const physicalNodeName = this.ring.get(virtualNodePosition);

    return this.nodes.get(physicalNodeName)
  }

  /**
   * Connect all Redis clients
   */
  async connect() {
    console.log('[VNodeHashRing] Connecting to all Redis nodes...');
    const connectPromises = Array.from(this.nodes.values()).map(node => node.client.connect());
    await Promise.all(connectPromises);
    console.log('[VNodeHashRing] All Redis nodes connected');
  }

  /**
   * Disconnect all Redis clients
   */
  async disconnect() {
    console.log('[VNodeHashRing] Disconnecting from all Redis nodes...');
    const disconnectPromises = Array.from(this.nodes.values()).map(node => node.client.quit());
    await Promise.all(disconnectPromises);
    console.log('[VNodeHashRing] All Redis nodes disconnected');
  }

  /**
   * SET operation: Store a key-value pair
   */
  async set(key, value, ttl = null) {
    const node = this.getNodeForKey(key);
    const valueStr = typeof value === 'string' ? value : JSON.stringify(value);
    
    try {
      if (ttl) {
        await node.client.setEx(key, ttl, valueStr);
      } else {
        await node.client.set(key, valueStr);
      }

      return {
        success: true,
        node: node.name,
        nodeIndex: node.id,
        key: key,
        hash: this.hashFunction(key)
      };
    } catch (error) {
      console.error(`[VNodeHashRing] SET error on ${node.name}:`, error);
      return {
        success: false,
        node: node.name,
        nodeIndex: node.id,
        key: key,
        error: error.message
      };
    }
  }

  /**
   * GET operation: Retrieve a value
   */
  async get(key) {
    const node = this.getNodeForKey(key);
    
    try {
      const value = await node.client.get(key);

      if (value === null) {
        return {
          success: false,
          node: node.name,
          nodeIndex: node.id,
          key: key,
          reason: 'key_not_found'
        };
      }

      // Try to parse JSON, fallback to string
      let parsedValue;
      try {
        parsedValue = JSON.parse(value);
      } catch {
        parsedValue = value;
      }

      return {
        success: true,
        node: node.name,
        nodeIndex: node.id,
        key: key,
        value: parsedValue
      };
    } catch (error) {
      console.error(`[VNodeHashRing] GET error on ${node.name}:`, error);
      return {
        success: false,
        node: node.name,
        nodeIndex: node.id,
        key: key,
        error: error.message
      };
    }
  }

  /**
   * DELETE operation: Remove a key
   */
  async delete(key) {
    const node = this.getNodeForKey(key);
    
    try {
      const result = await node.client.del(key);
      
      return {
        success: result === 1,
        node: node.name,
        nodeIndex: node.id,
        key: key
      };
    } catch (error) {
      console.error(`[VNodeHashRing] DELETE error on ${node.name}:`, error);
      return {
        success: false,
        node: node.name,
        nodeIndex: node.id,
        key: key,
        error: error.message
      };
    }
  }

  /**
   * Get statistics for all Redis nodes
   */
  async getAllStats() {
    const nodeStats = await Promise.all(
      Array.from(this.nodes.values()).map(async (node) => {
        try {
          const info = await node.client.info('stats');
          const keyspace = await node.client.info('keyspace');
          
          // Parse keyspace info to get key count
          const dbMatch = keyspace.match(/db0:keys=(\d+)/);
          const keyCount = dbMatch ? parseInt(dbMatch[1]) : 0;
          
          // Parse stats info
          const hitsMatch = info.match(/keyspace_hits:(\d+)/);
          const missesMatch = info.match(/keyspace_misses:(\d+)/);
          
          const hits = hitsMatch ? parseInt(hitsMatch[1]) : 0;
          const misses = missesMatch ? parseInt(missesMatch[1]) : 0;
          const total = hits + misses;
          const hitRate = total > 0 ? ((hits / total) * 100).toFixed(2) : '0.00';

          return {
            nodeId: node.id,
            nodeName: node.name,
            host: node.host,
            port: node.port,
            keys: keyCount,
            hits: hits,
            misses: misses,
            hitRate: `${hitRate}%`
          };
        } catch (error) {
          console.error(`[VNodeHashRing] Stats error on ${node.name}:`, error);
          return {
            nodeId: node.id,
            nodeName: node.name,
            host: node.host,
            port: node.port,
            error: error.message
          };
        }
      })
    );

    const totalKeys = nodeStats.reduce((sum, s) => sum + (s.keys || 0), 0);
    const totalHits = nodeStats.reduce((sum, s) => sum + (s.hits || 0), 0);
    const totalMisses = nodeStats.reduce((sum, s) => sum + (s.misses || 0), 0);
    const overallHitRate = totalHits + totalMisses > 0
      ? ((totalHits / (totalHits + totalMisses)) * 100).toFixed(2)
      : '0.00';

    return {
      nodeCount: this.nodes.size,
      totalKeys: totalKeys,
      overallHitRate: `${overallHitRate}%`,
      nodes: nodeStats
    };
  }

  /**
   * Get distribution of keys across Redis nodes
   */
  async getDistribution() {
    const stats = await this.getAllStats();
    
    const distribution = stats.nodes.map(node => ({
      nodeId: node.nodeId,
      nodeName: node.nodeName,
      keyCount: node.keys || 0,
      percentage: 0
    }));

    const totalKeys = distribution.reduce((sum, d) => sum + d.keyCount, 0);
    
    if (totalKeys > 0) {
      distribution.forEach(d => {
        d.percentage = ((d.keyCount / totalKeys) * 100).toFixed(2);
      });
    }

    return distribution;
  }

  /**
   * Get mapping of all keys to their Redis nodes
   */
  async getKeyMappings() {
    const mappings = new Map();
    
    await Promise.all(
      Array.from(this.nodes.values()).map(async (node) => {
        try {
          const keys = await node.client.keys('*');
          keys.forEach(key => {
            mappings.set(key, {
              nodeIndex: node.id,
              nodeName: node.name
            });
          });
        } catch (error) {
          console.error(`[VNodeHashRing] Keys error on ${node.name}:`, error);
        }
      })
    );

    return mappings;
  }

  /**
   * Visualize the ring (for debugging)
   */
  visualizeRing() {
    const visualization = [];
    
    this.sortedKeys.forEach((position, index) => {
      const nodeName = this.ring.get(position);
      const nextPosition = this.sortedKeys[(index + 1) % this.sortedKeys.length];
      
      // Calculate the range this node covers
      let range;
      if (nextPosition > position) {
        range = nextPosition - position;
      } else {
        // Wrap around case
        range = (this.hashSpace - position) + nextPosition;
      }
      
      const percentage = (range / this.hashSpace * 100).toFixed(2);
      
      visualization.push({
        position: position,
        nodeName: nodeName,
        rangeSize: range,
        percentage: percentage + '%'
      });
    });

    return visualization;
  }

  /**
   * Clear all Redis nodes
   */
  async clearAll() {
    await Promise.all(
      Array.from(this.nodes.values()).map(async (node) => {
        try {
          await node.client.flushDb();
          console.log(`[VNodeHashRing] Cleared ${node.name}`);
        } catch (error) {
          console.error(`[VNodeHashRing] Clear error on ${node.name}:`, error);
        }
      })
    );
  }
}

module.exports = ConsistentHashRingWithVNodes;