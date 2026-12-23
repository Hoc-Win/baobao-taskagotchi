from pathlib import Path

import streamlit as st

import services

# Display-only mappings: mood label (decided in services) -> picture / emoji.
ASSETS = Path(__file__).parent / "assets"
MOOD_IMAGE = {
    "sleepy": str(ASSETS / "aeris_sleepy.png"),
    "tired": str(ASSETS / "aeris_bored.png"),
    "okay": str(ASSETS / "aeris_neutral.png"),
    "energized": str(ASSETS / "aeris_excited.png"),
}
MOOD_EMOJI = {"sleepy": "💤", "tired": "😴", "okay": "🙂", "energized": "✨"}
FILTERS = {"All": "all", "To do": "open", "Done": "done"}

st.set_page_config(page_title="Baobao the Taskagotchi", page_icon="🥟", layout="wide")
st.title("🥟 Baobao the Taskagotchi")

col_pet, col_tasks = st.columns([1, 2], gap="large")

# ---------- Baobao (left) ----------
with col_pet:
    pet = services.get_pet_status()
    st.image(MOOD_IMAGE[pet["mood"]], width=220)
    st.subheader(f"{MOOD_EMOJI[pet['mood']]} Baobao is {pet['mood']}")
    st.progress(pet["energy"] / 100, text=f"Energy: {pet['energy']}/100")
    with st.expander("How does energy work?"):
        st.markdown(
            f"- Each completed task gives **+{services.COMPLETION_BOOST:g}**.\n"
            f"- She loses **{services.DECAY_PER_HOUR:g} per hour** of real time, "
            "even while the app is closed.\n"
            "- Energy stays between 0 and 100.\n"
            f"- Under {services.SLEEPY_BELOW} she's asleep, under "
            f"{services.TIRED_BELOW} tired, under {services.OKAY_BELOW} okay, "
            "otherwise energized."
        )

# ---------- Tasks (right) ----------
with col_tasks:
    with st.form("add_task", clear_on_submit=True):
        title = st.text_input("New task", placeholder="What needs doing?")
        if st.form_submit_button("Add"):
            if services.add_task(title) is None:
                st.warning("Type a task title first.")
            else:
                st.rerun()

    choice = st.radio("Show", list(FILTERS), horizontal=True)
    tasks = services.list_tasks_filtered(FILTERS[choice])

    # Fixed height: the list scrolls inside, the rest of the page stays put.
    with st.container(height=420):
        if not tasks:
            st.caption("No tasks here.")
        for task in tasks:
            col_title, col_done, col_delete = st.columns([6, 2, 2])
            if task.completed_at:
                col_title.markdown(f"~~{task.title}~~ ✅")
            else:
                col_title.write(task.title)
                # on_click runs before the rerun, so Baobao updates right away.
                col_done.button("Complete", key=f"done_{task.id}",
                                on_click=services.complete_task,
                                args=(task.id,))
            col_delete.button("Delete", key=f"del_{task.id}",
                              on_click=services.delete_task, args=(task.id,))
