export DB_USER=serverapi
export DB_PASSWORD=postgres
#export DB_HOST=172.17.0.1
export DB_HOST=localhost
export DB_NAME=linkmaker
export DB_PORT=5435
export GPT_API_KEY=
export POLYGON_API_URL=
export GOOGLE_CLIENT_ID=
export GOOGLE_CLIENT_SECRET=

python manage.py makemigrations app
python manage.py migrate
python manage.py listener
