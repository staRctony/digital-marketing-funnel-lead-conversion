import mysql.connector
from getpass import getpass

connection = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password=getpass("Enter MySQL password: "),
    database="marketing_funnel"
)

if connection.is_connected():
    print("Successfully connected to MySQL!")

connection.close()