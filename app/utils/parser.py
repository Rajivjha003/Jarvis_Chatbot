from PyPDF2 import PdfReader
import io
from langchain.text_splitter import RecursiveCharacterTextSplitter
import pandas as pd
import psycopg2
import os

splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=200)


def parse_pdf(file_bytes: bytes):
    pdf = PdfReader(io.BytesIO(file_bytes))
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    return splitter.split_text(text)

def parse_sql_table(table_name: str):
    conn = psycopg2.connect(
        dbname=os.getenv("POSTGRES_DB_NAME", "ecommerce"),
        user=os.getenv("POSTGRES_DB_USER", "postgres"),
        password=os.getenv("POSTGRES_DB_PASSWORD", "admin"),
        host=os.getenv("POSTGRES_DB_HOST", "localhost"),
        port=os.getenv("POSTGRES_DB_PORT", "5432")
    )
    df = pd.read_sql_query(f"SELECT * FROM {table_name};", conn)
    conn.close()
    rows = df.to_dict(orient="records")
    text_blob = "\n".join([str(row) for row in rows])
    return splitter.split_text(text_blob)
