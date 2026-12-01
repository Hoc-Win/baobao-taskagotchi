import streamlit as st

import services

# Display-only mapping: mood label (decided in services) -> emoji.
MOOD_EMOJI = {"tired": "😴", "okay": "🙂", "energized": "✨"}

st.set_page_config(page_title="Echora", page_icon="✨")
st.title("Echora")

# ---------- Aeris ----------
pet = services.get_pet_status()
st.subheader(f"{MOOD_EMOJI[pet['mood']]} Aeris is {pet['mood']}")
st.progress(pet["energy"] / 100, text=f"Energy: {pet['energy']}/100")

st.divider()

# ---------- Add task ----------
with st.form("add_task", clear_on_submit=True):
    title = st.text_input("New task", placeholder="What needs doing?")
    if st.form_submit_button("Add"):
        if services.add_task(title) is None:
            st.warning("Type a task title first.")
        else:
            st.rerun()

# ---------- Task list ----------
tasks = services.list_tasks()
if not tasks:
    st.caption("No tasks yet. Add one above.")

for task in tasks:
    col_title, col_done, col_delete = st.columns([6, 2, 2])
    if task.completed_at:
        col_title.markdown(f"~~{task.title}~~ ✅")
    else:
        col_title.write(task.title)
        # on_click runs before the rerun, so the energy bar above is fresh.
        col_done.button("Complete", key=f"done_{task.id}",
                        on_click=services.complete_task, args=(task.id,))
    col_delete.button("Delete", key=f"del_{task.id}",
                      on_click=services.delete_task, args=(task.id,))
