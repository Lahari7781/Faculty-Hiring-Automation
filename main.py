import os
import base64
from typing import List
import time
from google_apis import Create_Service  # Corrected import

class GmailException(Exception):
    """gmail base exception class"""

class NoEmailFound(GmailException):
    """no email found"""

def search_emails(query_string: str, label_ids: List = None):
    try:
        message_list_response = service.users().messages().list(
            userId='me',
            labelIds=label_ids,
            q=query_string
        ).execute()

        message_items = message_list_response.get('messages', [])
        next_page_token = message_list_response.get('nextPageToken', None)
        
        while next_page_token:
            message_list_response = service.users().messages().list(
                userId='me',
                labelIds=label_ids,
                q=query_string,
                pageToken=next_page_token
            ).execute()

            message_items.extend(message_list_response.get('messages', []))
            next_page_token = message_list_response.get('nextPageToken', None)
        return message_items
    except Exception as e:
        raise NoEmailFound('No emails returned')

def get_file_data(message_id, attachment_id):
    response = service.users().messages().attachments().get(
        userId='me',
        messageId=message_id,
        id=attachment_id
    ).execute()

    file_data = base64.urlsafe_b64decode(response.get('data').encode('UTF-8'))
    return file_data

def get_message_detail(message_id, msg_format='metadata', metadata_headers: List = None):
    message_detail = service.users().messages().get(
        userId='me',
        id=message_id,
        format=msg_format,
        metadataHeaders=metadata_headers
    ).execute()
    return message_detail

if __name__ == '__main__':
    CLIENT_FILE = 'client-secret.json'
    API_NAME = 'gmail'
    API_VERSION = 'v1'
    SCOPES = ['https://mail.google.com/']
    service = Create_Service(CLIENT_FILE, API_NAME, API_VERSION, SCOPES)  # Adjusted function name

    query_string = 'subject:resume has:attachment'
    custom_save_location = r"E:\PROHACK\RESUMES"  # Replace with your desired directory

    # Create the directory if it does not exist
    if not os.path.exists(custom_save_location):
        os.makedirs(custom_save_location)
        print(f"Created directory: {custom_save_location}")

    email_messages = search_emails(query_string)

    total_attachments = 0

    for email_message in email_messages:
        message_detail = get_message_detail(email_message['id'], msg_format='full', metadata_headers=['parts'])
        message_detail_payload = message_detail.get('payload', {})
        
        if 'parts' in message_detail_payload:
            for msg_payload in message_detail_payload['parts']:
                file_name = msg_payload['filename']
                body = msg_payload['body']
                if 'attachmentId' in body:
                    attachment_id = body['attachmentId']
                    attachment_content = get_file_data(email_message['id'], attachment_id)
                    
                    file_path = os.path.join(custom_save_location, file_name)
                    with open(file_path, 'wb') as f:
                        f.write(attachment_content)
                        total_attachments += 1
                        print(f'File {file_name} is saved at {file_path}')
        time.sleep(0.5)

    print(f'\nTotal Attachments Downloaded: {total_attachments}')
