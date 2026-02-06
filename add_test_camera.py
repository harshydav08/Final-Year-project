"""Quick script to add laptop camera for testing"""
import sqlite3

conn = sqlite3.connect('students.db')
cursor = conn.cursor()

# Get section ID for 8CS-A
cursor.execute('SELECT id FROM sections WHERE name = ?', ('8CS-A',))
result = cursor.fetchone()

if result:
    section_id = result[0]
    # Check if camera 0 already exists
    cursor.execute('SELECT id FROM cameras WHERE camera_index = 0')
    existing = cursor.fetchone()
    
    if not existing:
        cursor.execute('''
            INSERT INTO cameras (camera_index, section_id, location, status)
            VALUES (0, ?, ?, ?)
        ''', (section_id, 'Laptop Camera (Testing)', 'active'))
        conn.commit()
        print('✅ Added laptop camera (index 0) for section 8CS-A')
    else:
        print(f'ℹ️ Laptop camera already exists with ID {existing[0]}')
        # Update it to be active and linked to 8CS-A
        cursor.execute('''
            UPDATE cameras 
            SET section_id = ?, location = ?, status = ?
            WHERE id = ?
        ''', (section_id, 'Laptop Camera (Testing)', 'active', existing[0]))
        conn.commit()
        print('✅ Updated laptop camera for section 8CS-A')
else:
    print('❌ Section 8CS-A not found! Please add it in Admin Panel first.')

conn.close()
print('\n🎯 You can now use "Start Recognition" from the dashboard!')
