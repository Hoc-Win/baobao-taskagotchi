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
ROW = [5, 2.2, 2.2, 0.8, 0.8]  # task | added | completed | done | delete

st.set_page_config(page_title="Baobao the Taskagotchi", page_icon="🥟", layout="wide")

# Trim Streamlit's default top/bottom padding so the page fits one screen.
# Cosmetic only: if a future Streamlit renames these, the space just comes back.
st.markdown("""
<style>
.block-container, [data-testid="stMainBlockContainer"] {
    padding-top: 2.5rem; padding-bottom: 0.5rem;
}
h2 { padding-top: 0; }
</style>
""", unsafe_allow_html=True)

col_pet, col_tasks = st.columns([1, 2], gap="large")

# ---------- Baobao (left) ----------
with col_pet:
    st.header("🥟 Baobao the Taskagotchi")
    pet = services.get_pet_status()
    st.image(MOOD_IMAGE[pet["mood"]], width=220)
    st.subheader(f"{MOOD_EMOJI[pet['mood']]} Baobao is {pet['mood']}")
    st.progress(pet["energy"] / 100, text=f"Energy: {pet['energy']}/100")
    with st.expander("How does energy work?"):
        # Fixed height: the explainer scrolls inside instead of growing the page.
        st.container(height=72, border=False).caption(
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
    # Enter submits; the send arrow stays greyed out while the box is empty.
    new_title = st.chat_input("New task... press Enter to add")
    if new_title is not None and services.add_task(new_title) is None:
        st.toast("Type a task title first.")

    choice = st.radio("Show", list(FILTERS), horizontal=True,
                      label_visibility="collapsed")
    tasks = services.list_tasks_filtered(FILTERS[choice])

    # Column labels stay put above the scrolling list.
    head = st.columns(ROW)
    for col, label in zip(head, ["**Task**", "**Added**", "**Completed**", "", ""]):
        col.markdown(label)

    with st.container(height=440):
        if not tasks:
            st.caption("No tasks here.")
        for task in tasks:
            c_title, c_added, c_done_at, c_done, c_del = st.columns(
                ROW, vertical_alignment="center")
            if task.completed_at:
                c_title.markdown(f"~~{task.title}~~")
            else:
                c_title.write(task.title)
                # on_click runs before the rerun, so Baobao updates right away.
                c_done.button("✅", key=f"done_{task.id}", help="Complete",
                              on_click=services.complete_task, args=(task.id,))
            c_added.caption(services.format_task_time(task.created_at))
            c_done_at.caption(services.format_task_time(task.completed_at))
            c_del.button("🗑️", key=f"del_{task.id}", help="Delete",
                         on_click=services.delete_task, args=(task.id,))
