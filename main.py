import streamlit as st
from datetime import date

import sqlite3
from pathlib import Path

db_path = Path(__file__).with_name("healthmate.db")

with sqlite3.connect(db_path) as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS water (
            id INTEGER PRIMARY KEY,
            amount_ml INTEGER NOT NULL,
            logged_date TEXT NOT NULL
        )
    """)

st.title("HealthMate")
st.write("Your personal health and wellness tracker.")

st.header("Water Tracker")

amount = st.number_input(
    "Water consumed (ml)",
    min_value = 50,
    max_value = 2000,
    value = 250,
    step = 50
)

if st.button("Add water"):
    today = date.today().isoformat()

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "INSERT INTO water (amount_ml, logged_date) VALUES (?, ?)",
            (amount, today)
        )

    st.success(f"Saved {amount} ml of water.")

with sqlite3.connect(db_path) as connection:
    records = connection.execute(
        "SELECT id, amount_ml, logged_date FROM water"
    ).fetchall()

st.subheader("Water history")

history = []

for record in records:
    history.append({
        "ID": record[0],
        "Water (ml)": record[1],
        "Date": record[2]
    })

st.dataframe(history, hide_index=True)

today = date.today().isoformat()

with sqlite3.connect(db_path) as connection:
    result = connection.execute(
        "SELECT SUM(amount_ml) FROM water WHERE logged_date = ?",
        (today,)
    ).fetchone()

total = result[0]

if total is None:
    total = 0

st.metric("today's water", f"{total} ml")

goal = st.number_input("Your daily water goal(ml)",
                       min_value = 100,
                       value = 2000,
                       step = 100)
progress = min(total/goal, 1.0)
st.progress(progress)

remaining = max(goal - total, 0)

if total >= goal:
    st.success("Daily goal reached!")
else:
    st.write(f"Remaining to your goal: {remaining} ml")   

st.write(f"Total entries: {len(records)}")     

st.subheader("Delete an entry")

if records:
    entry_ids = []
    for record in records:
     entry_ids.append(record[0])

    selected_id = st.selectbox(
        "Choose the entry ID to delete",
        entry_ids
    )
    if st.button("Delete selected entry"):
        with sqlite3.connect(db_path) as connection:
            connection.execute("DELETE FROM water WHERE id = ?",
                               (selected_id,))
        st.rerun()
else:
    st.write("No entries to delete.")            

st.header("Sleep TRacker")

with sqlite3.connect(db_path) as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS sleep (
            id INTEGER PRIMARY KEY,
            hours REAL NOT NULL,
            logged_date TEXT NOT NULL
        )
    """)
sleep_hours = st.number_input(
    "Hours slept",
    min_value = 0.0,
    max_value = 24.0,
    value = 8.0,
    step = 0.5
    )

if st.button("Save sleep"):
    today = date.today().isoformat()

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "INSERT INTO sleep (hours, logged_date) VALUES (?, ?)",
            (sleep_hours, today)
        )

    st.success(f"Saved {sleep_hours} hours of sleep.")

with sqlite3.connect(db_path) as connection:
    sleep_records = connection.execute(
        "SELECT id, hours, logged_date FROM sleep"
        ). fetchall()

    st.subheader("Sleep history")
    sleep_history = []

for record in sleep_records:
    sleep_history.append({
        "ID": record[0],
        "hours": record[1],
        "Date": record[2],
    })
st.dataframe(sleep_history, hide_index= True) 

st.subheader("Delete a sleep entry")
if sleep_records:
    sleep_ids =[]

    for sleep_record in sleep_records:
        sleep_ids.append(sleep_record[0])

        selected_sleep_id = st.selectbox(
            "Choose the sleep entry id to delete",
            sleep_ids
        )
        if st.button("Delete selected sleep entry"):
            with sqlite3.connect(db_path) as connection:
                connection.execute(
                    "DELETE FROM sleep WHERE id = ?",
                    (selected_sleep_id,)
                )
        st.rerun()
else:
    st.write("No sleep entries to delete.")    

st.header("Food Tracker")
food_name = st.text_input("Food name")

calories = st.number_input ("Calories",
                           min_value = 0,
                           value = 0,
                           step = 1)
with sqlite3.connect(db_path) as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS food (
            id INTEGER PRIMARY KEY,
            food_name TEXT NOT NULL,
            calories INTEGER NOT NULL,
            logged_date TEXT NOT NULL
        )
    """)