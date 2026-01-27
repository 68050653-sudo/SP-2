import duckdb

con = duckdb.connect("4rum.db")

"""
Unauthenticated User Feature
"""

def register(username: str, password: str):
    if not username or not password:
        return False

    try:
        # check duplicate username
        result = con.execute(
            "SELECT 1 FROM users WHERE username = ?",
            [username]
        ).fetchone()

        if result:
            return False

        # insert student (user_type_id = 2)
        con.execute(
            """
            INSERT INTO users (username, password, user_type_id)
            VALUES (?, hash(?), 2)
            """,
            [username, password]
        )
        return True
    except:
        return False

def login(username: str, password: str):
    if not username or not password:
        return False

    try:
        result = con.execute(
            """
            SELECT ut.user_type
            FROM users u
            JOIN user_types ut ON u.user_type_id = ut.id
            WHERE u.username = ?
              AND u.password = hash(?)
            """,
            [username, password]
        ).fetchone()

        if not result:
            return False

        return result[0]
    except:
        return False

"""
Student Feature
"""

def get_all_courses_by_user(username: str):
    try:
        rows = con.execute(
            """
            SELECT c.id AS course_id, c.name AS course_name
            FROM courses c
            JOIN course_users cu ON c.id = cu.course_id
            JOIN users u ON u.id = cu.user_id
            WHERE u.username = ?
            ORDER BY c.id
            """,
            [username]
        ).fetchall()

        return [
            {"course_id": str(r[0]), "course_name": r[1]}
            for r in rows
        ]
    except:
        return []

def get_post_count_by_course(course_id: int):
    try:
        result = con.execute(
            "SELECT COUNT(*) FROM posts WHERE course_id = ?",
            [course_id]
        ).fetchone()
        return result[0]
    except:
        return 0

def get_top_ten_course_posts_with_offset(course_id: int, offset: int):
    try:
        rows = con.execute(
            """
            SELECT title, content
            FROM posts
            WHERE course_id = ?
            ORDER BY id
            LIMIT 10 OFFSET ?
            """,
            [course_id, offset]
        ).fetchall()

        return [
            {"title": r[0], "content": r[1]}
            for r in rows
        ]
    except:
        return []

def create_course_post(course_id: int, title: str, content: str, author_username: str):
    if not title or not content:
        return False

    try:
        user = con.execute(
            "SELECT id FROM users WHERE username = ?",
            [author_username]
        ).fetchone()

        if not user:
            return False

        con.execute(
            """
            INSERT INTO posts (title, content, author_id, course_id)
            VALUES (?, ?, ?, ?)
            """,
            [title, content, user[0], course_id]
        )
        return True
    except:
        return False

def get_post_count_by_author_and_course(author_username: str, course_id: int):
    try:
        result = con.execute(
            """
            SELECT COUNT(*)
            FROM posts p
            JOIN users u ON p.author_id = u.id
            WHERE u.username = ?
              AND p.course_id = ?
            """,
            [author_username, course_id]
        ).fetchone()
        return result[0]
    except:
        return 0

def get_posts_by_author_and_course(username: str, course_id: int, offset: int):
    try:
        rows = con.execute(
            """
            SELECT p.id, p.title, p.content
            FROM posts p
            JOIN users u ON p.author_id = u.id
            WHERE u.username = ?
              AND p.course_id = ?
            ORDER BY p.id
            LIMIT 10 OFFSET ?
            """,
            [username, course_id, offset]
        ).fetchall()

        if not rows:
            return None

        return [
            {"post_id": r[0], "title": r[1], "content": r[2]}
            for r in rows
        ]
    except:
        return None

def update_post(post_id: int, title: str, content: str):
    if not title or not content:
        return False

    try:
        result = con.execute(
            "SELECT 1 FROM posts WHERE id = ?",
            [post_id]
        ).fetchone()

        if not result:
            return False

        con.execute(
            """
            UPDATE posts
            SET title = ?, content = ?
            WHERE id = ?
            """,
            [title, content, post_id]
        )
        return True
    except:
        return False

def delete_post(post_id: int):
    try:
        result = con.execute(
            "SELECT 1 FROM posts WHERE id = ?",
            [post_id]
        ).fetchone()

        if not result:
            return False

        con.execute(
            "DELETE FROM posts WHERE id = ?",
            [post_id]
        )
        return True
    except:
        return False

"""
Admin Feature
"""

def create_course(course_name: str):
    if not course_name or course_name.strip() == "":
        return False

    try:
        dup = con.execute(
            "SELECT 1 FROM courses WHERE name = ?",
            [course_name]
        ).fetchone()

        if dup:
            return False

        con.execute(
            "INSERT INTO courses (name) VALUES (?)",
            [course_name]
        )
        return True
    except:
        return False

def add_user_to_course(username: str, course_id: int):
    try:
        user = con.execute(
            "SELECT id FROM users WHERE username = ?",
            [username]
        ).fetchone()

        if not user:
            return False

        dup = con.execute(
            """
            SELECT 1 FROM course_users
            WHERE user_id = ? AND course_id = ?
            """,
            [user[0], course_id]
        ).fetchone()

        if dup:
            return False

        con.execute(
            """
            INSERT INTO course_users (user_id, course_id)
            VALUES (?, ?)
            """,
            [user[0], course_id]
        )
        return True
    except:
        return False

def get_users_and_post_count_in_course():
    try:
        rows = con.execute(
            """
            SELECT
                c.name AS course_name,
                COUNT(DISTINCT cu.user_id) AS user_count,
                COUNT(DISTINCT p.id) AS post_count
            FROM courses c
            LEFT JOIN course_users cu ON c.id = cu.course_id
            LEFT JOIN posts p ON c.id = p.course_id
            GROUP BY c.name
            ORDER BY c.name
            """
        ).fetchall()

        return [
            {
                "course_name": r[0],
                "user_count": r[1],
                "post_count": r[2]
            }
            for r in rows
        ]
    except:
        return []
