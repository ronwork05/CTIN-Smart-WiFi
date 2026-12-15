FROM alpine:3.21

ENV TZ=UTC

RUN apk add --no-cache freeradius freeradius-postgresql freeradius-utils tzdata

COPY raddb /etc/raddb-templates
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod 755 /usr/local/bin/entrypoint.sh

EXPOSE 1812/udp 1813/udp

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
