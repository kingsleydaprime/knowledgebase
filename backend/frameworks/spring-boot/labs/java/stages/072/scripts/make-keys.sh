#!/bin/sh
# Makes the keys that our programs use between each other, in keys/. Never put them into git.
set -eu
umask 077   # only we may read them
mkdir -p keys/callers keys/tls

# Who is calling? The private key stays with notifications. The app only gets the public one.
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out keys/notifications-private.pem
openssl pkey -in keys/notifications-private.pem -pubout -out keys/callers/notifications.pem

# Our customers: the app signs their tokens with this pair. Everybody else asks it for the public half.
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out keys/users-private.pem
openssl pkey -in keys/users-private.pem -pubout >> keys/users-private.pem

# TLS: a small office of our own, which signs a certificate for each program.
cd keys/tls
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 \
  -subj "/CN=Mama Put office" -keyout office.key -out office.crt
for name in app notifications; do
  openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -subj "/CN=$name" -keyout $name.key -out $name.csr
  printf 'subjectAltName=DNS:localhost,DNS:%s,IP:127.0.0.1\n' $name > names.txt
  openssl x509 -req -in $name.csr -CA office.crt -CAkey office.key -CAcreateserial -days 90 -extfile names.txt -out $name.crt
done
rm -f ./*.csr names.txt
