import urllib.parse

def escape_wifi_value(val):
    """Escapes special characters in WiFi SSID and Password fields."""
    if not val:
        return ""
    for char in ['\\', ';', ',', ':', '"']:
        val = val.replace(char, '\\' + char)
    return val

def format_wifi_payload(ssid, password, security):
    """Constructs a standard WiFi QR connection string."""
    ssid = ssid.strip()
    password = password.strip()
    
    if not ssid:
        return ""

    sec_type = "WPA"
    if security == "WEP":
        sec_type = "WEP"
    elif security == "None":
        sec_type = "nopass"
    elif security == "WPA3":
        sec_type = "WPA3"

    escaped_ssid = escape_wifi_value(ssid)
    escaped_pwd = escape_wifi_value(password)

    if sec_type == "nopass":
        return f"WIFI:S:{escaped_ssid};T:nopass;;"
    return f"WIFI:S:{escaped_ssid};T:{sec_type};P:{escaped_pwd};;"

def format_vcard_payload(first_name, last_name, phone, email, org, title, url):
    """Constructs a standard vCard 3.0 contact string."""
    first_name = first_name.strip()
    last_name = last_name.strip()
    phone = phone.strip()
    email = email.strip()
    org = org.strip()
    title = title.strip()
    url = url.strip()

    if not first_name and not last_name:
        return ""

    vcard = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{last_name};{first_name};;;"
    ]
    if first_name or last_name:
        vcard.append(f"FN:{first_name} {last_name}".strip())
    if phone:
        vcard.append(f"TEL;TYPE=CELL:{phone}")
    if email:
        vcard.append(f"EMAIL;TYPE=INTERNET:{email}")
    if org:
        vcard.append(f"ORG:{org}")
    if title:
        vcard.append(f"TITLE:{title}")
    if url:
        vcard.append(f"URL:{url}")
    vcard.append("END:VCARD")
    
    return "\n".join(vcard)

def format_email_payload(to, subject, body):
    """Constructs an email mailto URI."""
    to = to.strip()
    subject = subject.strip()
    body = body.strip()

    if not to:
        return ""

    encoded_sub = urllib.parse.quote(subject)
    encoded_body = urllib.parse.quote(body)
    
    return f"mailto:{to}?subject={encoded_sub}&body={encoded_body}"

def format_sms_payload(phone, body):
    """Constructs an SMS smsto URI."""
    phone = phone.strip()
    body = body.strip()

    if not phone:
        return ""

    return f"smsto:{phone}:{body}"
