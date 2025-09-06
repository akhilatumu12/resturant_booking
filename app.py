import sqlite3
import streamlit as st
from datetime import datetime

# ----------------- Page Config -----------------
st.set_page_config(page_title="🍽️ Restaurant Booking", page_icon="🍴", layout="wide")

# ----------------- Custom CSS for Colors -----------------
st.markdown(
    """
    <style>
    /* Full page background */
    body {
        background: linear-gradient(to right, #ffecd2, #fcb69f);
        color: #333333;
    }
    /* Main title styling */
    .stApp h1 {
        color: #d35400;
        font-size: 3rem;
        text-align: center;
    }
    /* Subheader styling */
    .stApp h2, .stApp h3 {
        color: #e67e22;
    }
    /* Button styling */
    div.stButton > button:first-child {
        background-color: #f39c12;
        color: white;
        font-weight: bold;
        border-radius: 12px;
        padding: 0.5rem 1rem;
    }
    /* Input boxes */
    input[type="text"], input[type="password"], input[type="number"], input[type="time"], input[type="date"] {
        border-radius: 8px;
        padding: 0.5rem;
    }
    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #f6e0b5;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ----------------- Database Setup -----------------
conn = sqlite3.connect("restaurant.db", check_same_thread=False)
c = conn.cursor()

# Create Users table
c.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT,
    name TEXT
)
""")

# Create Bookings table
c.execute("""
CREATE TABLE IF NOT EXISTS bookings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    date TEXT,
    time TEXT,
    guests INTEGER,
    status TEXT
)
""")
conn.commit()

# ----------------- Streamlit UI -----------------
st.title("🍽️ Restaurant Table Booking System")

# Sidebar menu
menu = ["Home", "Register", "Login", "Admin"]
choice = st.sidebar.selectbox("Menu", menu)

# ----------------- Home -----------------
if choice == "Home":
    st.subheader("Welcome to Our Restaurant Booking System")
    st.write("👉 Use the menu on the left to Register, Login, or Admin access.")

# ----------------- Register -----------------
elif choice == "Register":
    st.subheader("📝 Create a New Account")
    new_user = st.text_input("Enter Username")
    new_pass = st.text_input("Enter Password", type="password")
    name = st.text_input("Full Name")

    if st.button("Register"):
        try:
            c.execute(
                "INSERT INTO users(username, password, name) VALUES(?,?,?)",
                (new_user, new_pass, name)
            )
            conn.commit()
            st.success("✅ Account Created! Please login from the Login page.")
        except:
            st.error("⚠️ Username already exists. Try another one.")

# ----------------- Login -----------------
elif choice == "Login":
    st.subheader("🔑 Login to Book a Table")

    # Initialize session state variables
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.name = None
        st.session_state.is_admin = False

    if not st.session_state.logged_in:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            c.execute(
                "SELECT * FROM users WHERE username=? AND password=?",
                (username, password)
            )
            result = c.fetchone()

            if result:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.name = result[2]

                # Check if admin
                if username == "admin":
                    st.session_state.is_admin = True
                    st.success("✅ Logged in as Admin")
                else:
                    st.session_state.is_admin = False
                    st.success(f"🎉 Welcome {result[2]} 👋 You are logged in now!")
                    # Balloon animation
                    st.balloons()
            else:
                st.error("❌ Invalid Credentials")
    else:
        if st.session_state.is_admin:
            st.info("⚡ You are logged in as Admin. Go to Admin page from sidebar.")
        else:
            st.success(f"Welcome back, {st.session_state.name} 👋")
            st.balloons()  # Balloons animation for logged-in users

            # ---- Booking Form ----
            st.subheader("📅 Book Your Table")
            date = st.date_input("Select Date")
            time = st.time_input("Select Time")
            guests = st.number_input("Number of Guests", 1, 20)

            if st.button("Proceed to Fake Payment"):
                st.info("💳 Redirecting to Fake Payment Gateway...")
                pay_choice = st.radio(
                    "Select Payment Result:",
                    ["Success ✅", "Failure ❌"],
                    key="payment_radio"
                )

                if pay_choice == "Success ✅":
                    c.execute(
                        "INSERT INTO bookings(username, date, time, guests, status) VALUES(?,?,?,?,?)",
                        (st.session_state.username, str(date), str(time), guests, "Booked")
                    )
                    conn.commit()
                    st.success("🎉 Booking Confirmed!")
                    st.balloons()  # Balloons animation after booking
                else:
                    st.error("❌ Payment Failed. Try Again.")

            # ---- View Bookings ----
            st.subheader("📖 Your Bookings")
            c.execute("SELECT * FROM bookings WHERE username=?", (st.session_state.username,))
            bookings = c.fetchall()

            for b in bookings:
                st.write(f"🪑 Table on {b[2]} at {b[3]} for {b[4]} guests | Status: {b[5]}")
                if b[5] == "Booked":
                    if st.button(f"Cancel Booking {b[0]}", key=f"cancel_{b[0]}"):
                        c.execute("UPDATE bookings SET status=? WHERE id=?", ("Cancelled", b[0]))
                        conn.commit()
                        st.warning("❌ Booking Cancelled")

            # ---- Logout ----
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.username = None
                st.session_state.name = None
                st.session_state.is_admin = False
                st.success("✅ Logged out successfully")

# ----------------- Admin -----------------
elif choice == "Admin":
    if "is_admin" in st.session_state and st.session_state.is_admin:
        st.subheader("🔐 Admin Dashboard")

        # Show all bookings
        st.subheader("📊 All Bookings in the System")
        c.execute("SELECT * FROM bookings")
        all_bookings = c.fetchall()
        if all_bookings:
            for b in all_bookings:
                st.write(f"ID: {b[0]} | User: {b[1]} | Date: {b[2]} | Time: {b[3]} | Guests: {b[4]} | Status: {b[5]}")
        else:
            st.info("No bookings yet.")

        # Update booking status
        st.subheader("✏️ Update Booking Status")
        booking_id = st.number_input("Enter Booking ID to update", min_value=1, step=1)
        new_status = st.selectbox("Select New Status", ["Confirmed", "Cancelled", "Pending"])
        if st.button("Update Status"):
            c.execute("UPDATE bookings SET status=? WHERE id=?", (new_status, booking_id))
            conn.commit()
            st.success(f"✅ Booking {booking_id} updated to {new_status}")

        # See registered users
        st.subheader("👥 Registered Users")
        c.execute("SELECT username, name FROM users")
        all_users = c.fetchall()
        for u in all_users:
            st.write(f"Username: {u[0]} | Name: {u[1]}")

        # ---- Admin Logout ----
        st.subheader("🚪 Logout")
        if st.button("Logout as Admin"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.session_state.name = None
            st.session_state.is_admin = False
            st.success("✅ Admin logged out successfully")

    else:
        st.warning("🚫 Only Admin can access this page. Please log in as admin first.")
