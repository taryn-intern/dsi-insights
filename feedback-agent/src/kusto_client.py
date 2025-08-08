from azure.kusto.data import KustoClient as AKustoClient, KustoConnectionStringBuilder
import pandas as pd

# Kusto query for customer product engagement details
CUSTOMER_PRODUCT_ENGAGEMENT_QUERY = """
let CustomerProductEngaementDetail = database('cxedata').CRM_DimCustomerProduct
| join kind=inner (database('cxedata').DimTenant) on $left.TenantId == $right.TenantId
| join kind=inner (database('cxedata').DimCustomer) on $left.TPID == $right.TPID
| join kind=inner (database('cxedata').CRM_DimCustomerProductNotes) on $left.CustomerProductId == $right.CustomerProductId
| project Customer=TPAccountName, Feedback=Notes, TPID, TenantId, TenantName, CustomerProductId, CRMProductName, Owner, OwnerType, SalesStage, CreatedDate, ModifiedDate, NotesModifiedOnDate=ModifiedOn, NotesCreatedBy=CreatedBy
| CustomerProductEngaementDetail
| where NotesModifiedOnDate >= ago(30d)
| where CRMProductName == 'Data Security Investigations (DSI)'
"""

# Handles Kusto query and data extraction

class KustoClientWrapper:
    def __init__(self, cluster: str, database: str):
        self.cluster = cluster
        self.database = database
        # Interactive login (will prompt for MSFT account)
        self.kcsb = KustoConnectionStringBuilder.with_interactive_login(self.cluster)
        self.client = AKustoClient(self.kcsb)

    def run_query(self, query: str) -> pd.DataFrame:
        response = self.client.execute(self.database, query)
        df = pd.DataFrame([row.to_dict() for row in response.primary_results[0]])
        return df

    def get_customer_product_engagement(self) -> pd.DataFrame:
        """Get customer product engagement data using the predefined query"""
        return self.run_query(CUSTOMER_PRODUCT_ENGAGEMENT_QUERY)

# Example usage (for testing, use in another script or notebook):
# if __name__ == "__main__":
#     cluster = "https://cxedataplatformcluster.westus2.kusto.windows.net"
#     database = "cxedata"
#     query = "..."
