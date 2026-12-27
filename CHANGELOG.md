# Changelog

## Unreleased

- A project, dataset or bucket that fails because of a lost connection or too many requests is left out of the file, so "missing only" tries it again. Before, it was saved as having no access or no BigQuery.

## 2.0.0

The first release since 1.0.1, which has been removed from PyPI.

**Fixed**

- The package can be imported. 1.0.1 was built so that `from bigquerydave_package...` didn't work.
- Installing it installs the Google libraries it needs. `oauth2client`, which Google no longer supports, is gone.
- All your projects are listed, not just the first page of them.
- `loadgcpprojects` stopped at a project with no organization.
- `showbqtables` stopped after the first table.
- `showsample` cut off the last character.
- `loadgcsbuckets` reported "no bucket access" for every project, and `loadgcsfiles` stopped before loading its table.
- `loadprojadmins` failed when asked for missing projects only.
- `loadgcpfolders` never wrote headings in a new file, and `loadgcpprojectresources` repeated them when adding to one.
- `loadbqtabledef` lost the columns of views, and tabs in the sample data broke the file.
- One table, folder, bucket or project you don't have access to no longer stops or spoils the rest.
- Asking for "missing only" works before the table exists.

**Changed**

- Pressing Enter in a menu cancels. Before, it could replace a table.
- `estimate_query` and the list methods return their results as well as printing them.
- `bq()` accepts a project, and `estimate_query` a default dataset.
- Built-in project and dataset names are gone. The modules ask instead.
- The load modules use all the projects in `gcp_projects`. The bucket ones can be limited to names like `%sales%`.
- `loadgcsfiles` calls its column `filename`. It was `filenanme`.
- schemawizard is only needed by the load modules: `pip install bigquerydave_package[inventory]`
- Python 3.10 or later is required.
- The license is GPL v3, as in the LICENSE file. The 1.0.1 page said MIT.

**Removed**

- `showprojectonwer`. Use `loadprojadmins`.
- All data files.
