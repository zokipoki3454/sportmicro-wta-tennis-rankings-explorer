"""Streamlit UI for exploring Sportmicro tennis rankings."""

from client import SportmicroAPIError, SportmicroClient

client = SportmicroClient()


def main() -> None:
    # Delayed import keeps the data client and its tests usable without UI extras.
    import streamlit as st

    st.set_page_config(page_title="WTA Tennis Rankings Explorer", page_icon="🎾", layout="wide")
    st.title("WTA Tennis Rankings Explorer")
    st.caption("Browse the raw ranking records returned by Sportmicro. Ranking fields are shown as supplied.")

    with st.sidebar:
        st.header("Ranking options")
        ranking_type = st.selectbox("Tour", ("wta", "atp"), index=0)
        ranking_class = st.selectbox("Ranking", ("official", "now"), index=0)
        lang = st.text_input("Response language", value="en", help="Sportmicro language code, for example en.")
        load = st.button("Load rankings", type="primary")

    if not load:
        st.info("Choose ranking options and select **Load rankings** to request data.")
        return

    try:
        with st.spinner("Loading rankings from Sportmicro…"):
            records = client.get_rankings(ranking_type, ranking_class, lang.strip() or "en")
    except SportmicroAPIError as exc:
        st.error(str(exc))
        st.caption("Check your network and SPORTMICRO_API_KEY configuration, then retry.")
        return
    except ValueError as exc:
        st.error(str(exc))
        return

    if not records:
        st.info("Sportmicro returned no ranking records for this selection.")
        return

    st.success(f"Loaded {len(records)} ranking record(s).")
    # No undocumented ranking response fields are assumed; show returned fields as-is.
    st.dataframe(records, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
