# Methods

### bq and gcp

```python
from bigquerydave_package.bigquerydave import bq, gcp
```

| Method | What it does |
| --- | --- |
| `bq(project_id=None)` | Uses your default project unless you name one |
| `bq().estimate_query(query, default_dataset=None)` | How many bytes the query would read. It is not run. `default_dataset` is `'project.dataset'`, for queries that name tables without one. |
| `bq().list_bq_datasets()` | The datasets in the project |
| `bq().list_bq_tables(dataset_id)` | The tables in `'dataset'` or `'project.dataset'` |
| `gcp().list_gcp_projects()` | Every project you can see |

### Show modules

Run these with `py -m bigquerydave_package.` and the name. They ask for what they need.

| Module | What it shows |
| --- | --- |
| `showgcp` | Your projects, and the datasets in your default project |
| `showcost` | How many bytes a query, or a file with a query in it, would read |
| `showsample` | The first row of a table |
| `showbqdatasets` | The description, labels and tables of a dataset |
| `showbqtables` | The size, partitions and cluster fields of each table in a dataset |
| `showbuckets` | The storage buckets in a project |
| `showbucketacl` | Who has access to a bucket |
| `showbucket_uniformaccess` | Whether a bucket has the same access rules for all its files |
| `showiam` | Who has access to a project, on screen or in a file |
| `showorg` | The folders and organization a project belongs to |
| `showfolders` | The details of a folder |

### Load modules

These keep an inventory. Each one saves a tab separated file in the current folder, then loads it into a Postgres table. They need schemawizard, which asks for your Postgres connection the first time:

```
pip install bigquerydave_package[inventory]
```

Run them in this order, because each reads the table made by an earlier one. In each menu, make the file first, then load the table.

| Module | File | Table | Reads |
| --- | --- | --- | --- |
| `loadgcpprojects` | projects.tsv | gcp_projects | |
| `loadgcpprojectresources` | project_resource.tsv | project_resource | gcp_projects |
| `loadgcpfolders` | folder_details.tsv | folder_details | project_resource |
| `loadprojadmins` | bigquery_admin.tsv | bqadmins | gcp_projects |
| `loadbqdatasets` | bqdatasets.csv | bqdatasets | gcp_projects |
| `loadbqtables` | bqtables.csv | bqtables | bqdatasets |
| `loadbqtabledef` | bqcolumns.csv | bqcolumns | bqtables |
| `loadgcsbuckets` | projectbuckets.tsv | projectbuckets | gcp_projects |
| `loadgcsfiles` | gcsbuckets.tsv | gcsbuckets | gcp_projects |

Loading a table replaces what was in it with the file.

**Keep these files private.** They describe your organization's systems, and bqcolumns.csv holds sample values from your tables. If you use Git, leave them out of it.
