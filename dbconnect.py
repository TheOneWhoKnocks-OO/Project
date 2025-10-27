import mysql.connector
def makeConn():
    conn = mysql.connector.connect(
        host ="localhost",
        user="root",
        password="12345",
        database="students"
        )
    return conn


