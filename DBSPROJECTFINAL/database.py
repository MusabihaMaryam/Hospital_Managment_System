# import oracledb

# # Define your database connection details
# username = "system"
# password = "W@ter996"
# dsn = "localhost:1521/orcl"

# try:
#     # Establish a connection to the Oracle database
#     connection = oracledb.connect(user=username, password=password, dsn=dsn)
#     print("Connection established successfully.")
# except oracledb.Error as e:
#     print(f"Error connecting to the database: {e}")
    
#     connection.close()
import oracledb
from typing import Optional, List, Dict, Any

class DatabaseManager:
    def __init__(self):
        self.username = "system"
        self.password = "W@ter996"
        self.dsn = "localhost:1521/orcl"
        self.connection = None

    def connect(self) -> bool:
        """Establish connection to Oracle database"""
        try:
            self.connection = oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=self.dsn
            )
            print("Database connection established successfully.")
            return True
        except oracledb.Error as e:
            print(f"Error connecting to database: {e}")
            return False

    def disconnect(self) -> None:
        """Close the database connection"""
        if self.connection:
            self.connection.close()
            print("Database connection closed.")

        if commit: # type: ignore
            self.connection.commit()
    print("COMMIT executed")

def execute_query(self, query: str, params: Optional[tuple] = None, commit: bool = False) -> Optional[List[Dict]]:
    """
        Execute a SQL query and return results as a list of dictionaries
        
        Args:
            query: SQL query to execute
            params: Parameters for the query
            commit: Whether to commit the transaction
            
        Returns:
            List of dictionaries representing rows, or None if error
        """
    try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            
            if commit:
                self.connection.commit()
            
            # For SELECT statements, return results
            if query.strip().upper().startswith("SELECT"):
                columns = [col[0] for col in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            
            return None
    except oracledb.Error as e:
            print(f"Error executing query: {e}")
            self.connection.rollback()
            return None
    finally:
            if 'cursor' in locals():
                cursor.close()

    def call_procedure(self, proc_name: str, params: Optional[list] = None) -> Optional[Any]:
        """
        Call a stored procedure
        
        Args:
            proc_name: Name of the stored procedure
            params: List of parameters
            
        Returns:
            Result if any, None if error
        """
        try:
            cursor = self.connection.cursor()
            
            # Prepare parameters with placeholders
            param_placeholders = ",".join([":" + str(i+1) for i in range(len(params or []))])
            
            # Call the procedure
            cursor.callproc(proc_name, params or [])
            
            # If the procedure returns something
            if cursor.description:
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
                return results
            
            return None
        except oracledb.Error as e:
            print(f"Error calling procedure {proc_name}: {e}")
            self.connection.rollback()
            return None
        finally:
            if 'cursor' in locals():
                cursor.close()

# Initialize database connection when module is imported
db = DatabaseManager()
db.connect()


import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)