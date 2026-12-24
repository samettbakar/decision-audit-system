# Decision Audit System, bulut demosu (AWS Lambda konteyneri).
# Sürüm kapısı: "kontrol" aşamasında test_demo.py koşar. Bir sayı değişirse ya da anahtar bulunursa paket oluşmaz.
FROM public.ecr.aws/lambda/python:3.13@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a AS kontrol
COPY app.py index.html demo.json onizleme.png /paket/
COPY font/ /paket/font/
COPY test_demo.py /test/
RUN chmod -R a+rX /paket && PAKET=/paket python3 /test/test_demo.py

FROM public.ecr.aws/lambda/python:3.13@sha256:52dd585ea7dcaf2f13d7fc3c8413472c9afac1747dd56177e37bdaa94852c23a
ARG SURUM=1.0.0
ENV DEMO_SURUM=${SURUM}
COPY --from=kontrol /paket/ ${LAMBDA_TASK_ROOT}/
CMD ["app.handler"]
