# bigquerydave

A simple Python wrapper for BigQuery: see what a query would cost before you run it, and list your projects, datasets, tables, storage buckets and who has access to them.

### What it does

- **Estimates queries**: how many bytes a query would read, without running it, for free
- **Lists** your projects, datasets, tables, folders and storage buckets
- **Shows who has access** to a project or a bucket
- **Keeps an inventory** of it all in Postgres, if you want one

It only reads from Google Cloud. It doesn't change anything there.

### Install

Python 3.10 or later is required.

```
pip install bigquerydave_package
```

Then sign in to Google with the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install). You only need to do this once.

```
gcloud init
gcloud auth application-default login
```

### Example

```python
from bigquerydave_package.bigquerydave import bq, gcp

gcp().list_gcp_projects()

bq().list_bq_datasets()                  # in your default project
bq('my-project').list_bq_tables('mydataset')

bq().estimate_query('SELECT CURRENT_TIMESTAMP')
```

Each one prints its result and also returns it.

### From the command line

```
py -m bigquerydave_package.showcost "SELECT CURRENT_TIMESTAMP"
py -m bigquerydave_package.showcost query.sql
py -m bigquerydave_package.showbuckets
```

[Methods](https://github.com/daveskura/bigquerydave/blob/main/methods.md) lists the rest.

### Lessons and examples

- [lessons](https://github.com/daveskura/bigquerydave/tree/main/lessons): eight short BigQuery lessons, from previewing data for free to designing tables
- [examples](https://github.com/daveskura/bigquerydave/tree/main/examples): SQL and batch files for creating, loading and querying tables

### More

- [Changelog](https://github.com/daveskura/bigquerydave/blob/main/CHANGELOG.md): what changed in each version

### License

GNU General Public License v3. See [LICENSE](https://github.com/daveskura/bigquerydave/blob/main/LICENSE).
