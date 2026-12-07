"""Rebuild the self-contained portal template after editing a service."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
variables = {key: f"[concat('{prefix}', uniqueString(resourceGroup().id))]"
             for key, prefix in {"store":"tfdata","plan":"tf-plan-","lookup":"tf-lookup-",
                                 "log":"tf-log-","gateway":"tf-gw-"}.items()}
storage = "Microsoft.Storage/storageAccounts"
site = "Microsoft.Web/sites"
plan = "Microsoft.Web/serverfarms"
loc = "[resourceGroup().location]"
def var(key):
    return f"[variables('{key}')]"
def rid(kind, key):
    return f"[resourceId('{kind}', variables('{key}'))]"
def child(key, tail):
    return f"[concat(variables('{key}'), '/{tail}')]"
store_id = rid(storage, "store")[1:-1]
key_expr = f"listKeys({store_id}, '2023-05-01').keys[0].value"
connection = ("[concat('DefaultEndpointsProtocol=https;AccountName=',variables('store'),"
              f"';AccountKey=',{key_expr},';EndpointSuffix=',environment().suffixes.storage)]")
resources = [
    dict(type=storage, apiVersion="2023-05-01", name=var("store"), location=loc,
         kind="StorageV2", sku={"name":"Standard_LRS"},
         properties=dict(allowBlobPublicAccess=False, allowSharedKeyAccess=True,
                         minimumTlsVersion="TLS1_2", supportsHttpsTrafficOnly=True)),
    dict(type=storage+"/tableServices/tables", apiVersion="2023-05-01",
         name=child("store","default/CaseEvents"), dependsOn=[rid(storage,"store")], properties={}),
    dict(type=plan, apiVersion="2023-12-01", name=var("plan"), location=loc,
         sku={"name":"Y1","tier":"Dynamic"}, properties={}),
    dict(type="Microsoft.ApiManagement/service",apiVersion="2022-08-01",name=var("gateway"),
         location=loc,sku={"name":"Consumption","capacity":0},
         properties={"publisherEmail":"[parameters('contactEmail')]","publisherName":"Traffic Fines Lab"})
]
for app, folder, function, method in [
    ("lookup","fine-lookup","lookup","get"), ("log","case-log","events","post")
]:
    settings = dict(AzureWebJobsStorage=connection, WEBSITE_CONTENTAZUREFILECONNECTIONSTRING=connection,
                    WEBSITE_CONTENTSHARE=var(app), FUNCTIONS_WORKER_RUNTIME="node",
                    FUNCTIONS_EXTENSION_VERSION="~4", WEBSITE_NODE_DEFAULT_VERSION="~22")
    if app == "log":
        settings.update(TABLE_ACCOUNT=var("store"), TABLE_KEY=f"[{key_expr}]",
                        TABLE_ENDPOINT=f"[reference({store_id}, '2023-05-01').primaryEndpoints.table]")
    resources.append(dict(type=site,apiVersion="2023-12-01",name=var(app),location=loc,
                          kind="functionapp",dependsOn=[rid(plan,"plan"),rid(storage,"store")],
                          properties=dict(serverFarmId=rid(plan,"plan"),httpsOnly=True,
                                          siteConfig=dict(minTlsVersion="1.2",ftpsState="Disabled",
                                                          appSettings=[dict(name=k,value=v) for k,v in settings.items()]))))
    config = {"bindings":[dict(name="req",type="httpTrigger",direction="in",authLevel="function",
                               methods=[method]),dict(name="res",type="http",direction="out")]}
    code = (root/"services"/folder/"index.js").read_text()
    resources.append(dict(type=site+"/functions",apiVersion="2023-12-01",name=child(app,function),
                          dependsOn=[rid(site,app)],properties=dict(config=config,files={"index.js":code})))
template = {"$schema":"https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#",
            "contentVersion":"1.0.0.0","parameters":{"contactEmail":{"type":"string",
            "metadata":{"description":"Administrator email for API Management service notices."}}},
            "variables":variables,"resources":resources}
(root/"infra"/"azuredeploy.json").write_text(json.dumps(template,indent=2)+"\n")
