import httpx
from selectolax.parser import HTMLParser
import os
from dotenv import load_dotenv
import resend

load_dotenv()

FROM_EMAIL = os.getenv("FROM_EMAIL")
TO_EMAIL = os.getenv("EMAIL_ADDRESS")

resend.api_key = os.getenv("RESEND_API_KEY")

def scrape_sep_data() -> tuple[str, str]:
    # get the random page
    url = "https://plato.stanford.edu/cgi-bin/encyclopedia/random"
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.6",
        "Connection": "keep-alive",
        "Host": "plato.stanford.edu",
        "Referer": "https://plato.stanford.edu/",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
        "Sec-GPC": "1",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138", "Brave";v="138"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"'
    }
    response = httpx.get(url, headers=headers)
    redirect_url = response.headers.get("Location")

    # scrape the page
    html = httpx.get("https://plato.stanford.edu" + redirect_url, headers=headers).text
    tree = HTMLParser(html)

    # get the title
    title = tree.css_first("h1").text()
    print(title)
    p_tags = tree.css("body div#container div#article p")
    content = ""
    for p in p_tags:
        if (p.text()):
            content += f"<div>{p.text()}</div>"
            content += "<br>"

    return title, content

def send_email(title: str, content: str) -> None:
    params: resend.Emails.SendParams = {
        "from": FROM_EMAIL, # configure this in resend
        "to": TO_EMAIL,
        "subject": title,
        "html": content
    }

    email: resend.Email = resend.Emails.send(params)

def main() -> None: 
    print("Hello from sep-scraper!")
    title, content = scrape_sep_data()
    send_email(title, content)
    print("Email sent successfully")

if __name__ == "__main__":
    main()