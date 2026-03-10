"""
Upgrade column lengths for AES ciphertext storage.

Usage:
    python migrate_aes_fields.py
"""
import pymysql
from config import env


SQLS = [
    "ALTER TABLE users MODIFY phone VARCHAR(255) DEFAULT NULL COMMENT '手机号(密文)'",
    "ALTER TABLE addresses MODIFY phone VARCHAR(255) NOT NULL COMMENT '手机号(密文)'",
    "ALTER TABLE patients MODIFY phone VARCHAR(255) NOT NULL COMMENT '就诊人手机号(密文)'",
    "ALTER TABLE patients MODIFY medical_id VARCHAR(255) DEFAULT NULL COMMENT '病历号(密文)'",
    "ALTER TABLE appointments MODIFY patient_phone VARCHAR(255) NOT NULL COMMENT '就诊人电话(快照密文)'",
]


def main():
    conn = pymysql.connect(
        host=env.MYSQL_HOST,
        port=int(env.MYSQL_PORT),
        user=env.MYSQL_USER,
        password=env.MYSQL_PASSWORD,
        database=env.MYSQL_DATABASE,
        charset="utf8mb4",
    )
    cur = conn.cursor()
    for sql in SQLS:
        cur.execute(sql)
        print("OK:", sql)
    conn.commit()
    cur.close()
    conn.close()
    print("AES字段结构升级完成。")


if __name__ == "__main__":
    main()
