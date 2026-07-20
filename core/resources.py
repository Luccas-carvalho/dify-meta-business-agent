"""One method per Meta Business Agent endpoint. Mirrors ezchat BizAI Resources."""
from .mappers import map_skill, map_business_info, map_settings


class Resources:
    def __init__(self, client):
        self.client = client

    # --- Onboarding ---
    def check_eligibility(self):
        return self.client.request("GET", "agent_eligibility")

    def start_onboarding(self, channel="whatsapp"):
        return self.client.request("POST", "agent_onboarding", query={"channel": channel})

    # --- Skills (v2 instructions) ---
    def list_skills(self, agent_id=None):
        query = {"agent_id": agent_id} if agent_id else None
        return self.client.request("GET", "agent_config/skills", query=query)

    def create_skill(self, payload):
        return self.client.request("POST", "agent_config/skills", body=map_skill(payload))

    def update_skill(self, skill_id, payload):
        return self.client.request("PUT", f"agent_config/skills/{skill_id}", body=map_skill(payload))

    def delete_skill(self, skill_id):
        return self.client.request("DELETE", f"agent_config/skills/{skill_id}")

    # --- Business info ---
    def get_business_info(self):
        return self.client.request("GET", "agent_config/business_info")

    def update_business_info(self, payload):
        return self.client.request("PUT", "agent_config/business_info", body=map_business_info(payload))

    # --- FAQ ---
    def create_faq(self, question, answer):
        return self.client.request("POST", "agent_config/faq", body={"question": question, "answer": answer})

    # --- Settings ---
    def get_settings(self):
        return self.client.request("GET", "agent_config/settings")

    def update_settings(self, payload):
        return self.client.request("PUT", "agent_config/settings", body=map_settings(payload))

    # --- Operate ---
    def run_agent_test(self, user_msg, conversation_id=None):
        body = {"user_msg": user_msg}
        if conversation_id:
            body["conversation_id"] = conversation_id
        return self.client.request("POST", "agent_test", body=body)

    def release_thread_control(self, to):
        path = f"~/business/whatsapp/phone_numbers/{self.client.phone_number_id}/thread_control"
        return self.client.request("POST", path, body={
            "messaging_product": "whatsapp", "action": "release", "to": to,
        })
