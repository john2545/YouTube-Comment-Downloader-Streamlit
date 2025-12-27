import streamlit as st
import io
import re
import requests
from youtube_comment_downloader import YoutubeCommentDownloader

# Page config
st.set_page_config(page_title="YouTube Comment Downloader", page_icon="💬")

st.title("💬 YouTube Comment Downloader")
st.write("Enter a YouTube URL to extract comments into a text file.")

# 1. Input URL
url = st.text_input("Paste YouTube URL:", placeholder="https://www.youtube.com/watch?v=...")

# Optional: Sort method
sort_order = st.radio("Sort by:", ("Popular", "Newest"), horizontal=True)
sort_value = 0 if sort_order == "Popular" else 1

if st.button("Extract Comments"):
    if not url:
        st.error("Please provide a URL.")
    else:
        try:
            # 2. Get Video Title
            with st.spinner('Fetching video info...'):
                r = requests.get(url)
                title_match = re.search(r'<title>(.*?)</title>', r.text)
                title = title_match.group(1).replace(' - YouTube', '') if title_match else 'youtube_comments'
                safe_title = re.sub(r'[<>:\"/\\|?*]', '_', title)

            # 3. Download Logic
            downloader = YoutubeCommentDownloader()
            generator = downloader.get_comments_from_url(url, sort_by=sort_value)
            
            # We use an IO string buffer instead of a physical file
            output = io.StringIO()
            
            count = 0
            status_text = st.empty() # Placeholder for progress updates
            
            for comment in generator:
                indent = '\t' if comment.get('reply') else ''
                author = comment.get('author', 'Unknown')
                text = comment.get('text', '').replace('\n', '\n' + indent)

                output.write(f'{indent}{author}:\n{indent}{text}\n{indent}{"-"*20}\n')
                
                count += 1
                if count % 50 == 0:
                    status_text.text(f"Downloaded {count} comments...")

            status_text.success(f"Done! Total comments extracted: {count}")

            # 4. Download Button
            st.download_button(
                label="Download TXT File",
                data=output.getvalue().encode('utf-8'),  # Convert to bytes
                file_name=f"{safe_title}.txt",
                mime="application/octet-stream"  # Forces proper filename handling
            )

        except Exception as e:
            st.error(f"An error occurred: {e}")
