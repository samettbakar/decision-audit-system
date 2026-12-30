# Decision Audit System, bulut sürümü (AWS Lambda konteyneri).
# Sürüm kapısı: "kontrol" aşamasında test_site.py koşar. Bir sayı değişirse ya da anahtar bulunursa paket oluşmaz.
FROM public.ecr.aws/lambda/python:3.13@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a AS kontrol
COPY app.py index.html data.json onizleme.png /paket/
COPY font/ /paket/font/
COPY test_site.py /test/
RUN chmod -R a+rX /paket && PAKET=/paket python3 /test/test_site.py

FROM public.ecr.aws/lambda/python:3.13@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a
ARG SURUM=1.0.0
ENV SITE_SURUM=${SURUM}
COPY --from=kontrol /paket/ ${LAMBDA_TASK_ROOT}/
CMD ["app.handler"]
