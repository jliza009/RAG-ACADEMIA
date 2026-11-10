import streamlit as st
# streamlit is the library that turns a Python script into a web app

from query import retrieve, generate_answer
# reuse your Phase 6 and 7 functions directly — no duplicate code

st.title("Neurodiversity in the Workplace — Research Companion")
# this renders as the big heading at the top of the page

st.write("Ask a question about workplace neurodiversity research, grounded in a corpus of academic papers.")
# a short subtitle/description under the title

question = st.text_input("Your question:")
# creates a text box on the page. Whatever the user types gets stored in
# the variable "question" — Streamlit automatically re-runs this whole
# script every time the user interacts with the page

if question:
    # only run this block if the user has actually typed something —
    # otherwise "question" is an empty string, which is falsy in Python

    with st.spinner("Searching papers and generating an answer..."):
        # st.spinner shows a loading message while the code inside runs —
        # useful here since generation can take a while, as you saw

        results = retrieve(question)
        answer = generate_answer(question, results)

    st.subheader("Answer")
    st.write(answer)
    # display the generated answer on the page

    with st.expander("Sources used"):
        # st.expander creates a collapsible section — keeps the page clean
        # by default, but lets a curious user click to see where the
        # answer came from

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        for doc, meta in zip(documents, metadatas):
            st.markdown(f"**{meta['source']}**")
            st.caption(doc[:300] + "...")
            # st.caption renders smaller, muted text — good for previews
            # that shouldn't compete visually with the main answer
            st.divider()
            # a thin horizontal line between each source, for readability