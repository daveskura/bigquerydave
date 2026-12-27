"""
  Dave Skura, 2023

  Save project owners and BigQuery or admin role members, including
  conditional IAM permissions, for each project in gcp_projects.
  Service accounts are excluded.

	py -m bigquerydave_package.loadprojadmins
"""
from bigquerydave_package import bqd, inventory


class gcpowners:
        def __init__(self):
                self.updated = 'Dec 25/2026'
                self.filename = 'bigquery_admin.tsv'
                self.tablename = 'bqadmins'

        def get_bqadmins(self, service, project_id):
                """Return project, role, member and IAM condition for each admin."""
                try:
                        bindings = bqd.get_policy_bindings(service, project_id)
                except Exception as e:
                        if not bqd.show_error(project_id, e):
                                return ''
                        return bqd.tsv_line([
                                project_id,
                                'The caller does not have permission',
                                '',
                                ''
                        ])

                rows = []

                for binding in bindings:
                        role = binding['role']
                        condition = (binding.get('condition') or {}).get('expression', '')

                        if not (
                                role == 'roles/owner'
                                or 'bigquery' in role.lower()
                                or 'admin' in role.lower()
                        ):
                                continue

                        for member in binding.get('members', []):
                                if 'serviceAccount:' not in member:
                                        rows.append(bqd.tsv_line([
                                                project_id,
                                                role,
                                                member,
                                                condition
                                        ]))

                return ''.join(rows) if rows else bqd.tsv_line([
                        project_id,
                        'none',
                        '',
                        ''
                ])

        def loadprojadmins(self, missingonly=False):
                db = inventory.get_db()
                sql = "SELECT DISTINCT projectid FROM gcp_projects WHERE projectid NOT LIKE 'sys-%' "

                if missingonly:
                        sql += inventory.if_table_exists(
                                db,
                                self.tablename,
                                'AND projectid NOT IN (SELECT project_id FROM bqadmins)'
                        )

                projects = db.query(sql + ' ORDER BY projectid') or []

                service = bqd.get_service()

                with inventory.open_file(
                        self.filename,
                        ['project_id', 'role', 'members', 'condition'],
                        missingonly
                ) as f:
                        for row in projects:
                                print(row[0])
                                f.write(self.get_bqadmins(service, row[0]))

                print(self.filename + ' saved')

        def load_table(self):
                inventory.load_table(self.filename, self.tablename)


if __name__ == '__main__':
        inventory.menu([
                ('Create file bigquery_admin.tsv for all projects in gcp_projects.', lambda: gcpowners().loadprojadmins(False)),
                ('Append to bigquery_admin.tsv for projects missing from table bqadmins only.', lambda: gcpowners().loadprojadmins(True)),
                ('Create/Load table bqadmins from bigquery_admin.tsv.', gcpowners().load_table),
        ])
