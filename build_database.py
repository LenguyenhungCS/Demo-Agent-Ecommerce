import os
import pandas as pd
import sqlite3

db_name = 'shop.db'    
data_folder = 'data'
conn = sqlite3.connect(db_name)

for filename in os.listdir(data_folder):
    path = os.path.join(data_folder, filename)
    df = pd.read_csv(path, encoding='utf-8')

    table_name = ' '.join(filename[:-4].split('_')[-2:])
    df.to_sql(table_name, conn, if_exists='replace', index=False)

    print(f"Đã nhập dữ liệu thành công vào bảng '{table_name}")

conn.close()
