import sqlite3

# connect to database
conn = sqlite3.connect("database.sqlite3")

# create cursor
cursor = conn.cursor()

# add revenue column
cursor.execute("ALTER TABLE product ADD COLUMN revenue DECIMAL DEFAULT 0")

print("✅ Revenue column added successfully!")

# save and close
conn.commit()
conn.close()