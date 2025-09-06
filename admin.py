import sqlite3

# Connect to the existing restaurant.db
conn = sqlite3.connect("restaurant.db")
c = conn.cursor()

# Insert admin user (username=admin, password=admin123)
c.execute("INSERT OR REPLACE INTO users (username, password, name) VALUES (?, ?, ?)", 
          ("admin", "admin123", "Administrator"))

conn.commit()
conn.close()

print("✅ Admin created successfully (username=admin, password=admin123)")
