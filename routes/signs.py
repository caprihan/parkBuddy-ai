# routes/signs_ai.py
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from services.auth_service import require_auth
from utils.logging import get_logger
from config import OCI_NAMESPACE, OCI_BUCKET_NAME
from openai import OpenAI
import oci
import base64
import json
import pytz

logger = get_logger(__name__)
signs_bp = Blueprint("signs", __name__, url_prefix="/signs")

# Load .env file from current directory
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)

# Now you can access the API key
openai_api_key = os.getenv("OPENAI_API_KEY")
oci_bucket_name = OCI_BUCKET_NAME
oci_namespace = OCI_NAMESPACE

if not openai_api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

# Set the key to OpenAI client fooBar2
client = OpenAI(api_key=openai_api_key)

# OPENAI_API_KEY = config.get("openai_api_key")
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]


def clean_llm_response(response):
    """Convert LLM response from Markdown string to proper JSON object"""
    if not response:
        return response

    # Extract content from the result field
    result_str = response.get("result", "")

    # Remove Markdown code block markers (```json and ```)
    if "```" in result_str:
        # Find the position of the first newline after ```json
        start_pos = result_str.find("\n")
        if start_pos != -1:
            # Find the position of the closing ```
            end_pos = result_str.rfind("```")
            if end_pos != -1:
                # Extract just the JSON content between the markers
                result_str = result_str[start_pos + 1 : end_pos].strip()

    # Parse the JSON string into a Python dictionary
    try:
        parsed_result = json.loads(result_str)
        # Replace the string with the parsed object
        response["result"] = parsed_result
    except json.JSONDecodeError as e:
        # If parsing fails, keep the cleaned string
        logger.error(f"Failed to parse JSON from LLM response: {e}")

    return response


# @signs_bp.route("/read_sign", methods=["POST"])
# @require_auth
# def analyze_parking_sign():
#     """
#     Analyze Parking Sign
#     ---
#     parameters:
#       - name: image_base64
#         in: body
#         type: string
#         required: true
#         description: Base64-encoded image of the parking sign.
#       - name: timestamp
#         in: body
#         type: string
#         required: false
#         description: Optional timestamp in ISO 8601 format (e.g., "2024-05-22T10:41:40Z").
#     responses:
#       200:
#         description: Analysis result of the parking sign.
#         examples:
#           application/json: {"result": {"Decision": "Yes", "Park Till": "2:00 PM", "Explanation": "You can park here until 2:00 PM."}}
#       400:
#         description: Missing or invalid image data.
#       500:
#         description: Internal server error.
#     """
#     try:
#         data = request.get_json()
#         image_base64 = data.get("image_base64")
#         timestamp_str = data.get("timestamp")  # Optional

#         if not image_base64:
#             return jsonify({"error": "Missing 'image_base64' in request body"}), 400

#         # Use provided timestamp if present, else use current time
#         if timestamp_str:
#             try:
#                 # Try to parse as ISO 8601 format
#                 now = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
#             except Exception:
#                 return jsonify(
#                     {
#                         "error": "Invalid timestamp format. Use ISO 8601 (e.g. '2024-05-22T10:41:40Z')"
#                     }
#                 ), 400
#         else:
#             now = datetime.now()

#         formatted_time = now.strftime("%I:%M %p")
#         day_of_week = now.strftime("%A")

#         # Craft the prompt
#         user_message = (
#             f"You are an experienced driver in Melbourne, Australia.\n"
#             f"I am going to be uploading an image to you for your analysis.\n"
#             f"If this image contains a parking sign can you help me interpret this parking sign?\n"
#             f"It’s currently {formatted_time} on {day_of_week}.\n"
#             f"Am I allowed to park at this spot?\n"
#             f"Format your answer as an object containing the following four attributes:\n"
#             f"- Current Day/Time: The {formatted_time} on {day_of_week}\n"
#             f"- Decision: Yes or No.\n"
#             f"- Park Till: If yes, include the time till when you can park.\n"
#             f"- Explanation: A brief explanation of why you can park.\n"
#             f"If the image does not contain a parking sign, please provide me a funny remark\n"
#             f"and respond by saying\n"
#             f"Hey! That doesn’t look like a parking sign to me...\n"
#             f"and add your funny remark about the image after this!"
#         )

#         # Prepare data URL
#         image_data_url = f"data:image/jpeg;base64,{image_base64}"

#         # Send to OpenAI Vision API
#         completion = client.chat.completions.create(
#             model="gpt-4o",
#             messages=[
#                 {
#                     "role": "user",
#                     "content": [
#                         {"type": "text", "text": user_message},
#                         {"type": "image_url", "image_url": {"url": image_data_url}},
#                     ],
#                 }
#             ],
#         )

#         result = completion.choices[0].message.content
#         return jsonify({"result": result})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500


@signs_bp.route("/read_sign", methods=["POST"])
@require_auth
def analyze_parking_sign():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        logger.info(f"Received data: {data}")

        if not data or "object_name" not in data:
            return jsonify({"error": "Missing object_name in request"}), 400

        object_name = data["object_name"]

        # Get the Australian Eastern timezone
        aus_tz = pytz.timezone("Australia/Melbourne")

        # Get client-provided time or use current time in AEST
        current_date_time = data.get("current_date_time")

        if current_date_time:
            try:
                # Parse the client-provided time (assumed to be in AEST)
                now = datetime.strptime(current_date_time, "%Y-%m-%d %H:%M")
                # Make it timezone-aware (AEST)
                now = aus_tz.localize(now)
            except ValueError as e:
                # Fall back to current time
                now = datetime.now(aus_tz)
        else:
            # Use the current time in AEST
            now = datetime.now(aus_tz)

        formatted_time = now.strftime("%I:%M %p")
        day_of_week = now.strftime("%A")

        # Calculate the lower integer hour boundary
        lower_hour_dt = now.replace(minute=0, second=0, microsecond=0)

        # Get hour for 12-hour format (e.g., 01, 08, 12)
        hour_12_str = lower_hour_dt.strftime("%I")
        # Get AM/PM part
        ampm = lower_hour_dt.strftime("%p")

        # Remove leading zero if present and hour is not 10, 11, or 12
        if hour_12_str.startswith("0") and hour_12_str not in ["10", "11", "12"]:
            lower_integer_hour_str = hour_12_str[1:] + " " + ampm
        else:
            lower_integer_hour_str = hour_12_str + " " + ampm

        # Handle 00 AM case (midnight) specifically as per example "00:31 AM ... between 00 AM and 1 AM"
        if lower_hour_dt.hour == 0:  # This means it's midnight (e.g., 00:00 to 00:59)
            lower_integer_hour_str = "0 AM"

        # Calculate the upper integer hour boundary
        upper_hour_dt = lower_hour_dt + timedelta(hours=1)

        hour_12_str_upper = upper_hour_dt.strftime("%I")
        ampm_upper = upper_hour_dt.strftime("%p")

        # Remove leading zero if present and hour is not 10, 11, or 12
        if hour_12_str_upper.startswith("0") and hour_12_str_upper not in [
            "10",
            "11",
            "12",
        ]:
            upper_integer_hour_str = hour_12_str_upper[1:] + " " + ampm_upper
        else:
            upper_integer_hour_str = hour_12_str_upper + " " + ampm_upper

        # Handle 00 AM case for upper boundary
        if upper_hour_dt.hour == 0:  # This means it's midnight (e.g., 00:00 to 00:59)
            upper_integer_hour_str = "0 AM"

        # Construct the new descriptive time string
        descriptive_time_string = (
            f"The current time is {formatted_time} on {day_of_week} "
            f"which is between {lower_integer_hour_str} and {upper_integer_hour_str} on {day_of_week}"
        )

        # Log the descriptive time string
        logger.info(f"Descriptive time string: {descriptive_time_string}")

        # Craft the prompt
        user_message = (
            f"You are an experienced driver in Melbourne, Australia.\n"
            f"I am going to be uploading an image to you for your analysis.\n"
            f"If this image contains a parking sign can you help me interpret this parking sign?\n"
            f"{descriptive_time_string}.\n"
            f"Am I allowed to park at this spot?\n"
            f"Format your answer as an object containing the following four attributes:\n"
            f"- parking_sign: yes\n"
            f"- current_day_time: {descriptive_time_string}\n"
            f"- decision: Yes or No.\n"
            f"- park_till: If yes, include the time till when you can park.\n"
            f"- explanation: A brief explanation of why you can park.\n"
            f"If the image does not contain a parking sign format your response as an object containing the following four attributes:\n"
            f"- parking_sign: no\n"
            f'- current_day_time: ""\n'
            f'- decision: ""\n'
            f'- park_till: ""\n'
            f"- explanation: Hey! That doesn’t look like a parking sign to me! Add a funny remark about the image after this!\n"
        )

        logger.info(f"User message: {user_message}")

        try:
            # --- NEW OCI LOGIC ---
            # Initialize OCI client using Instance Principals
            signer = oci.auth.signers.InstancePrincipalsSecurityTokenSigner()
            object_storage_client = oci.object_storage.ObjectStorageClient(
                config={}, signer=signer
            )

            # Download the image from OCI
            get_obj = object_storage_client.get_object(
                namespace_name=oci_namespace,
                bucket_name=oci_bucket_name,
                object_name=object_name,
            )
            image_bytes = get_obj.data.content

            # Encode the downloaded image bytes to base64
            image_base64 = base64.b64encode(image_bytes).decode("utf-8")
            # --- END OF NEW OCI LOGIC ---

            # Prepare data URL
            image_data_url = f"data:image/jpeg;base64,{image_base64}"

        except oci.exceptions.ServiceError as e:
            return jsonify(
                {"error": f"Could not retrieve image from storage: {e.code}"}
            ), 500

        # Send to OpenAI Vision API
        completion = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_message},
                        {"type": "image_url", "image_url": {"url": image_data_url}},
                    ],
                }
            ],
        )

        result = completion.choices[0].message.content
        response = {"result": result}
        logger.info(f"OpenAI Vision API response: {response}")
        return clean_llm_response(response)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
