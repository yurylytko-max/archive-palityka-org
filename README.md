# Research Archive - palityka.org

Welcome to your InvenioRDM instance.

## Overview

| Name | Description |
|---|---|
| ``Dockerfile`` | Dockerfile used to build your application image. |
| ``Pipfile`` | Python requirements installed via [pipenv](https://pipenv.pypa.io) |
| ``Pipfile.lock`` | Locked requirements (generated on first install). |
| ``app_data`` | Application data such as vocabularies. |
| ``assets`` | Web assets (CSS, JavaScript, LESS, JSX templates) used in the Webpack build. |
| ``docker`` | Example configuration for NGINX and uWSGI. |
| ``docker-compose.yml`` | Full infrastructure stack. |
| ``docker-services.yml`` | Common services for the Docker Compose files. |
| ``invenio.cfg`` | The Invenio application configuration. |
| ``static`` | Static files that need to be served as-is (e.g. images). |
| ``templates`` | Folder for your Jinja templates. |
| ``.invenio`` | Common file used by Invenio-CLI to be version controlled. |
| ``.invenio.private`` | Private file used by Invenio-CLI *not* to be version controlled. |
| ``.env.example`` | Env vars passed into docker containers. Template for .env file. |

## Documentation

To learn how to configure, customize, deploy and much more, visit
the [InvenioRDM Documentation](https://inveniordm.docs.cern.ch/).

## Useful links

* [REST API reference](https://inveniordm.docs.cern.ch/reference/rest_api_index/) - sometimes outdated, verify via devtools
* [Customize UI and etc.](https://inveniordm.docs.cern.ch/operate/customize/look-and-feel/) - but check actual sources, some var names differ
* [invenio command reference](https://inveniordm.docs.cern.ch/reference/cli_invenio/)
* [Sources](https://github.com/inveniosoftware/invenio-app-rdm/tree/master) + other repos from this organization

## Fresh setup

```
# git clone repo ...

cp .env.example .env
vim .env

docker compose up --build  -d
docker compose exec web-api invenio db init
docker compose exec web-api invenio db create
docker compose exec web-api invenio index init

docker compose exec web-api invenio roles create admin
docker compose exec web-api invenio access allow superuser-access role admin

docker compose exec web-api invenio rdm-records custom-fields init
docker compose exec web-api invenio rdm-records fixtures
docker compose exec web-api invenio rdm fixtures

docker compose exec web-api invenio users create <admin@gmail.com> --password <password> --active -c
docker compose exec web-api invenio roles add <admin@gmail.com> admin

docker compose exec web-api invenio files location r2default s3://archive-ubuntu --default

docker compose exec web-api invenio rdm-records rebuild-index
docker compose exec web-api invenio rdm rebuild-all-indices
```
