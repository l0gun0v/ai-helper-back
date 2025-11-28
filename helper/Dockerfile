FROM python:3.12-slim
RUN apt-get update
RUN apt-get -y install gcc

WORKDIR /code
COPY /helper/requirements.txt /code/requirements.txt
RUN /usr/local/bin/python -m pip install --upgrade pip
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV DockerHOME=/home/app/webapp

COPY /external /code/external
COPY /app /code/app
COPY /gpt /code/gpt
COPY /blockchain /code/blockchain
COPY /config /code/config
COPY /manage.py /code/manage.py
COPY /helper /code/helper
COPY /utils /code/utils
COPY /config /code/config
COPY /run.sh /code/run.sh

EXPOSE 8000

RUN chmod 777 /code/run.sh

CMD /code/run.sh