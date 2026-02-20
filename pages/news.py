import streamlit as st

st.set_page_config(
    page_title="News - Robogenie",
    page_icon="📰",
    layout="wide"
)

# Header
if st.button("← Back to Robogenie"):
    st.switch_page("app.py")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

# 3 News boxes as clickable links
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
        <a href="https://www.bbc.com/news" target="_blank" class="news-box bbc-box">
            <div class="box-icon">🔴</div>
            <div class="box-title">BBC News</div>
            <div class="box-subtitle">World & Top Stories</div>
            <div class="box-url">bbc.com/news</div>
        </a>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
        <a href="https://www.dinamalar.com" target="_blank" class="news-box dinamalar-box">
            <div class="box-icon">📰</div>
            <div class="box-title">Dinamalar</div>
            <div class="box-subtitle">Tamil News</div>
            <div class="box-url">dinamalar.com</div>
        </a>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
        <a href="https://tamil.oneindia.com" target="_blank" class="news-box oneindia-box">
            <div class="box-icon">📰</div>
            <div class="box-title">Oneindia Tamil</div>
            <div class="box-subtitle">Tamil News</div>
            <div class="box-url">tamil.oneindia.com</div>
        </a>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Optional RSS headlines preview
st.markdown("""
    <p style="text-align:center; color:#bbb; font-size:12px;">
        🖱️ Click any box above to open the website in a new tab
    </p>
""", unsafe_allow_html=True)
