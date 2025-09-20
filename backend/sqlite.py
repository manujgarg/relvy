import json
import sqlite3

class LogDatabase:
    def __init__(self, db_path=':memory:'):
        """
        Initialize the database connection and create the log table.
        """
        self.conn = sqlite3.connect(db_path)
        self.create_log_table()

    def create_log_table(self):
        """
        Create the logs table and indexes on important fields.
        """
        cursor = self.conn.cursor()

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log TEXT NOT NULL,
            timestamp TEXT,
            service_name TEXT,
            service_version TEXT,
            pod_name TEXT,
            span_id TEXT,
            trace_id TEXT
        )
        ''')

        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON logs(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_service_name ON logs(service_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_service_version ON logs(service_version)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_pod_name ON logs(pod_name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_span_id ON logs(span_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_trace_id ON logs(trace_id)')

        self.conn.commit()

    def insert_log(self, log_json):
        """
        Insert a single log JSON into the database.
        """
        cursor = self.conn.cursor()

        log_str = json.dumps(log_json)

        # Extract indexed fields
        timestamp = log_json.get('timestamp')
        service_name = log_json.get('resource_attributes', {}).get('service.name')
        service_version = log_json.get('resource_attributes', {}).get('service.version')
        pod_name = log_json.get('resource_attributes', {}).get('k8s.pod.name')
        span_id = log_json.get('fields', {}).get('span_id')
        trace_id = log_json.get('fields', {}).get('trace_id')

        cursor.execute('''
        INSERT INTO logs (log, timestamp, service_name, service_version, pod_name, span_id, trace_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (log_str, timestamp, service_name, service_version, pod_name, span_id, trace_id))

        self.conn.commit()

    def query(self, query):
        cursor = self.conn.cursor()
        cursor.execute(query)
        res = cursor.fetchall()
        try:
            return res
        except json.JSONDecodeError:
            print({"error": "Could not parse model response as JSON", "row": res})

    def get_table_schema_with_indexes(self, table_name: str) -> dict[str, list[str]]:
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT sql FROM sqlite_master
            WHERE type='table' AND name=?;
        """, (table_name,))
        table_sql_row = cursor.fetchone()
        table_sql = table_sql_row[0] if table_sql_row else None

        # Index definitions
        cursor.execute("""
            SELECT name, sql FROM sqlite_master
            WHERE type='index' AND tbl_name=? AND sql NOT NULL;
        """, (table_name,))
        indexes = [row[1] for row in cursor.fetchall() if row[1]]
        return {"table": table_sql, "indexes": indexes}

    def close(self):
        """
        Close the database connection.
        """
        self.conn.close()
