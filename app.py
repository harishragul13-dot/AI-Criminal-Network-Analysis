

import streamlit as st
import pandas as pd
import sqlite3
import networkx as nx
import matplotlib.pyplot as plt
from datetime import date

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="AI Criminal Network Analysis",
    page_icon="🔍",
    layout="wide"
)

DB_NAME = "criminal_network.db"


# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

def get_connection():
    return sqlite3.connect(DB_NAME)


def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            address TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crime_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER,
            crime_type TEXT,
            location TEXT,
            crime_date TEXT,
            description TEXT,
            FOREIGN KEY(person_id) REFERENCES persons(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS connections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person1 INTEGER,
            person2 INTEGER,
            connection_type TEXT,
            FOREIGN KEY(person1) REFERENCES persons(id),
            FOREIGN KEY(person2) REFERENCES persons(id)
        )
    """)

    conn.commit()

    # Insert sample data only when database is empty
    cursor.execute("SELECT COUNT(*) FROM persons")

    if cursor.fetchone()[0] == 0:

        persons = [
            ("Arun", 25, "Male", "Chennai"),
            ("Kumar", 30, "Male", "Coimbatore"),
            ("Ravi", 28, "Male", "Madurai"),
            ("Priya", 24, "Female", "Chennai"),
            ("Vijay", 32, "Male", "Salem")
        ]

        cursor.executemany("""
            INSERT INTO persons (name, age, gender, address)
            VALUES (?, ?, ?, ?)
        """, persons)

        records = [
            (1, "Theft", "Chennai", "2026-01-10", "Sample demonstration record"),
            (2, "Fraud", "Coimbatore", "2026-02-12", "Sample demonstration record"),
            (3, "Cybercrime", "Madurai", "2026-03-15", "Sample demonstration record"),
            (4, "Theft", "Chennai", "2026-04-10", "Sample demonstration record"),
            (5, "Fraud", "Salem", "2026-05-20", "Sample demonstration record")
        ]

        cursor.executemany("""
            INSERT INTO crime_records
            (person_id, crime_type, location, crime_date, description)
            VALUES (?, ?, ?, ?, ?)
        """, records)

        connections = [
            (1, 2, "Sample association"),
            (2, 3, "Sample association"),
            (3, 4, "Sample association"),
            (4, 5, "Sample association")
        ]

        cursor.executemany("""
            INSERT INTO connections
            (person1, person2, connection_type)
            VALUES (?, ?, ?)
        """, connections)

        conn.commit()

    conn.close()


# -----------------------------------
# DATA FUNCTIONS
# -----------------------------------

def get_persons():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM persons",
        conn
    )

    conn.close()

    return df


def get_crime_records():

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT
            crime_records.id,
            persons.name,
            crime_records.crime_type,
            crime_records.location,
            crime_records.crime_date,
            crime_records.description
        FROM crime_records
        LEFT JOIN persons
        ON crime_records.person_id = persons.id
    """, conn)

    conn.close()

    return df


# -----------------------------------
# DASHBOARD
# -----------------------------------

def dashboard():

    st.title("🔍 AI Powered Criminal Network Analysis")

    st.write(
        "A demonstration platform for exploring "
        "person records, crime records and recorded associations."
    )

    persons = get_persons()
    records = get_crime_records()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Persons",
        len(persons)
    )

    col2.metric(
        "Total Crime Records",
        len(records)
    )

    conn = get_connection()
    connections = pd.read_sql_query(
        "SELECT * FROM connections",
        conn
    )
    conn.close()

    col3.metric(
        "Recorded Connections",
        len(connections)
    )

    st.divider()

    st.subheader("📊 Crime Record Overview")

    if not records.empty:

        crime_counts = records["crime_type"].value_counts()

        st.bar_chart(crime_counts)

        st.subheader("Recent Records")

        st.dataframe(
            records,
            use_container_width=True
        )

    else:
        st.info("No crime records available.")


# -----------------------------------
# PERSON MANAGEMENT
# -----------------------------------

def persons_page():

    st.title("👤 Person Management")

    st.subheader("Add New Person")

    with st.form("person_form"):

        name = st.text_input("Person Name")

        age = st.number_input(
            "Age",
            min_value=1,
            max_value=120,
            value=18
        )

        gender = st.selectbox(
            "Gender",
            ["Male", "Female", "Other"]
        )

        address = st.text_input("Address")

        submitted = st.form_submit_button(
            "Add Person"
        )

        if submitted:

            if name.strip():

                conn = get_connection()

                conn.execute("""
                    INSERT INTO persons
                    (name, age, gender, address)
                    VALUES (?, ?, ?, ?)
                """, (
                    name.strip(),
                    age,
                    gender,
                    address
                ))

                conn.commit()
                conn.close()

                st.success("Person added successfully!")

                st.rerun()

            else:
                st.error("Please enter a name.")

    st.divider()

    st.subheader("All Persons")

    df = get_persons()

    st.dataframe(
        df,
        use_container_width=True
    )


# -----------------------------------
# CRIME RECORD MANAGEMENT
# -----------------------------------

def crime_records_page():

    st.title("📁 Crime Records")

    persons = get_persons()

    if persons.empty:
        st.warning("Add a person before creating a record.")
        return

    st.subheader("Add Crime Record")

    person_options = {
        f"{row['name']} (ID: {row['id']})": row["id"]
        for _, row in persons.iterrows()
    }

    with st.form("crime_form"):

        selected_person = st.selectbox(
            "Select Person",
            list(person_options.keys())
        )

        crime_type = st.selectbox(
            "Record Category",
            [
                "Theft",
                "Fraud",
                "Cybercrime",
                "Robbery",
                "Other"
            ]
        )

        location = st.text_input("Location")

        crime_date = st.date_input(
            "Record Date",
            value=date.today()
        )

        description = st.text_area(
            "Description"
        )

        submitted = st.form_submit_button(
            "Save Record"
        )

        if submitted:

            conn = get_connection()

            conn.execute("""
                INSERT INTO crime_records
                (person_id, crime_type, location,
                 crime_date, description)
                VALUES (?, ?, ?, ?, ?)
            """, (
                person_options[selected_person],
                crime_type,
                location,
                str(crime_date),
                description
            ))

            conn.commit()
            conn.close()

            st.success("Record saved successfully!")

            st.rerun()

    st.divider()

    st.subheader("All Records")

    records = get_crime_records()

    st.dataframe(
        records,
        use_container_width=True
    )


# -----------------------------------
# NETWORK ANALYSIS
# -----------------------------------

def network_analysis_page():

    st.title("🕸️ Network Analysis")

    st.write(
        "Visualize recorded associations between persons. "
        "A connection represents a stored association, "
        "not proof of criminal activity."
    )

    conn = get_connection()

    persons = pd.read_sql_query(
        "SELECT * FROM persons",
        conn
    )

    connections = pd.read_sql_query(
        "SELECT * FROM connections",
        conn
    )

    conn.close()

    if persons.empty:

        st.warning("No persons available.")

        return

    G = nx.Graph()

    for _, person in persons.iterrows():

        G.add_node(
            person["id"],
            label=person["name"]
        )

    for _, connection in connections.iterrows():

        G.add_edge(
            connection["person1"],
            connection["person2"],
            relation=connection["connection_type"]
        )

    st.subheader("Network Visualization")

    fig, ax = plt.subplots(figsize=(10, 7))

    pos = nx.spring_layout(
        G,
        seed=42
    )

    labels = {
        row["id"]: row["name"]
        for _, row in persons.iterrows()
    }

    nx.draw_networkx(
        G,
        pos,
        labels=labels,
        node_color="skyblue",
        node_size=2200,
        font_size=10,
        font_weight="bold",
        edge_color="gray",
        ax=ax
    )

    ax.axis("off")

    st.pyplot(fig)

    plt.close(fig)

    st.divider()

    st.subheader("Add Association")

    person_options = {
        f"{row['name']} (ID: {row['id']})": row["id"]
        for _, row in persons.iterrows()
    }

    names = list(person_options.keys())

    if len(names) >= 2:

        with st.form("connection_form"):

            person1 = st.selectbox(
                "First Person",
                names,
                key="person1"
            )

            person2 = st.selectbox(
                "Second Person",
                names,
                key="person2"
            )

            relation = st.selectbox(
                "Association Type",
                [
                    "Known association",
                    "Reported communication",
                    "Shared record",
                    "Other"
                ]
            )

            submitted = st.form_submit_button(
                "Add Association"
            )

            if submitted:

                id1 = person_options[person1]
                id2 = person_options[person2]

                if id1 == id2:

                    st.error("Select two different persons.")

                else:

                    conn = get_connection()

                    conn.execute("""
                        INSERT INTO connections
                        (person1, person2, connection_type)
                        VALUES (?, ?, ?)
                    """, (
                        id1,
                        id2,
                        relation
                    ))

                    conn.commit()
                    conn.close()

                    st.success("Association added!")

                    st.rerun()

    else:
        st.info("At least two persons are required.")


# -----------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------

def main():

    create_database()

    st.sidebar.title("🔍 Criminal Network")

    st.sidebar.write("Navigation")

    page = st.sidebar.radio(
        "Select Page",
        [
            "Dashboard",
            "Persons",
            "Crime Records",
            "Network Analysis"
        ]
    )

    st.sidebar.divider()

    st.sidebar.info(
        "AI Powered Criminal Network Analysis\n\n"
        "Educational demonstration project."
    )

    if page == "Dashboard":

        dashboard()

    elif page == "Persons":

        persons_page()

    elif page == "Crime Records":

        crime_records_page()

    elif page == "Network Analysis":

        network_analysis_page()


# -----------------------------------
# RUN APPLICATION
# -----------------------------------

if __name__ == "__main__":

    main()
