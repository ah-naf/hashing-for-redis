FROM nginx:1.25-alpine

RUN rm /etc/nginx/conf.d/default.conf

COPY nginx.conf /etc/nginx/nginx.conf

RUN apk add --no-cache wget

EXPOSE 80 8080

CMD ["nginx", "-g", "daemon off;"]