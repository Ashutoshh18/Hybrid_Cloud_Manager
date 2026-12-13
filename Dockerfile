FROM nginx:alpine

COPY demo/index.html /usr/share/nginx/html/index.html

EXPOSE 80