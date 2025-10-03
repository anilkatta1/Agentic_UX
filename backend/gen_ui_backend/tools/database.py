import psycopg2
from langchain_core.tools import tool

@tool
def execute_query(query: str) -> str:
    '''
    Execute a SQL query on the database and return the results.
    
    Schema of the tables:
    - customers(id, name, email, age, city)
    - employees(id, name, department, salary)
    
    Args:
        query: The SQL query to execute
        
    Returns:
        String representation of the query results
    '''
    try:
        conn = psycopg2.connect(
            dbname="testdb",
            user="admin",
            password="admin",
            host="localhost",
            port="5432"
        )

        cur = conn.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        
        # Get column names
        column_names = [desc[0] for desc in cur.description] if cur.description else []
        
        cur.close()
        conn.close()
        
        # Format the results
        if not rows:
            return "No results found."
            
        result = "Query Results:\n"
        result += " | ".join(column_names) + "\n"
        result += "-" * (len(" | ".join(column_names))) + "\n"
        
        for row in rows:
            result += " | ".join(str(cell) for cell in row) + "\n"
            
        return result
        
    except Exception as e:
        return f"Error executing query: {str(e)}" 