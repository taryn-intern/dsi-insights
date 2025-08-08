import os
import pandas as pd
import asyncio
import sys
import re
from dotenv import load_dotenv
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion

# Add the parent directory to sys.path so we can import kusto_client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from src.kusto_client import KustoClientWrapper

load_dotenv()

# LLM prompt logic and feedback summarization

class Summarizer:
    def __init__(self):
        self.agent = ChatCompletionAgent(
            service=AzureChatCompletion(
                endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
            ),
            name="DSI-Feedback-Summarizer",
            instructions="You are a product analyst reviewing customer call notes related to the 'Data Security Investigations (DSI)' product. Each note includes feedback from a specific customer. Your task is to categorize, group, and summarize feedback as described in the workflow.",
        )

    async def summarize(self, notes: str) -> pd.DataFrame:
        prompt = f"""
You are a product analyst reviewing customer call notes related to the "Data Security Investigations (DSI)" product. Each note includes feedback from a specific customer.
Your task is to:
Categorize each piece of feedback into one of the following:
  - Feature Request
  - UX Improvement (explicit UX feedback that our UX designers, researchers, and content designers want to know)
  - Bug Report
  - Uncategorized
Identify the customer who gave the feedback (use TPAccountName or TenantName).
Group similar feedback across customers and count how many customers mentioned the same or similar sentiment.
Assign a priority label (P0, P1, P2, or P3) based on the impact and urgency of the feedback:
  - P0 (highest priority): Critical issues affecting security, compliance, or major business impact
  - P1 (high priority): Important features or improvements that significantly impact user experience
  - P2 (medium priority): Nice-to-have features or minor improvements
  - P3 (lowest priority): Minor suggestions or low-impact requests
Provide reasoning for the priority assignment, explaining the impact and urgency.
Present the output in a single table with the following columns:
Category, Feedback, Count, Customer, Priority, Priority Reasoning, Rationale
Group all feedback under the appropriate category header.
If multiple customers mention similar feedback, group them under the same "Feedback" and increment the count per customer that mentioned it.
Rank the feedback in the table by highest to lowest count (i.e. highest-requested feedback to lowest).
Elaborate on the rationale (max 3 sentences) explaining the feedback in detail to give to the relevant feature team stakeholder more context on the feedback, why it's important, and what they should do.
Provide a singular table with at least 15 feedback rows, but as many as necessary.

Here are the notes:
{notes}

Return the table as a JSON array of objects with keys: Category, Feedback, Count, Customer, Priority, Priority Reasoning, Rationale.
"""
        response = await self.agent.get_response(messages=prompt)
        # Parse the LLM's JSON output
        import json
        # If response is a ChatMessageContent, extract .content, else use as string
        if hasattr(response, 'content'):
            content = response.content
        else:
            content = str(response)
        # If content is itself a ChatMessageContent, extract .content again
        if hasattr(content, 'content'):
            content = content.content
        # Remove Markdown code fences if present
        content = re.sub(r"^```.*?$", "", content.strip(), flags=re.MULTILINE)
        print("LLM raw response:\n", content)  # Debug print
        try:
            table = json.loads(content)
        except Exception as e:
            print("Failed to parse LLM response as JSON:", e)
            return pd.DataFrame()
        return pd.DataFrame(table)

# Example test: Pull from Kusto and summarize
# if __name__ == "__main__":
#     cluster = "https://cxedataplatformcluster.westus2.kusto.windows.net"
#     database = "cxedata"
#     query = """
#     database('cxedata').Fn_CRMCustomerProductCATProject()
#     | where CRMProductName == 'Data Security Investigations (DSI)'
#     | join kind=inner database('cxedata').CRM_DimCustomerProductNotes on CustomerProductId
#     | project CRMCustomerName, CRMProductName, Notes, LastNotesModifiedOn = ModifiedOn1
#     """
#     kusto = KustoClientWrapper(cluster, database)
#     df = kusto.run_query(query)
#     print("Pulled data from Kusto:")
#     print(df.head())
#     # Only use the first 5 notes for summarization to avoid rate limits. Remove or increase this limit later for full summarization.
#     notes = "\n".join(df["Notes"].dropna().astype(str).head(5))
#     summarizer = Summarizer()
#     summary_df = asyncio.run(summarizer.summarize(notes))
#     print("\nSummary Table:")
#     print(summary_df)
