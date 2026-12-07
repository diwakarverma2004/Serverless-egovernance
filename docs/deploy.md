# Azure deployment and GitHub submission, click by click

**Start the Azure deployment first.** While Azure provisions the gateway, upload the repository to GitHub. Budget about 10 minutes to start deployment, 10 minutes for GitHub, 15 minutes for gateway setup and tests, and 10 minutes for evidence and rehearsal. Azure provisioning time and student subscription restrictions can extend the exercise beyond an hour.

## 1. Unpack the project and open Azure

1. Download the project ZIP. On Windows, right-click it and choose **Extract All → Extract**. On macOS, double-click it.
2. Open the extracted **traffic-fines** folder. At the top level you should see **README.md**, **services**, **infra**, **docs**, and **evidence**.
3. Open [Azure portal](https://portal.azure.com/) and sign in to the account with your Azure subscription. In the search bar at the top, type **Subscriptions**, select the service, and verify you see an active subscription. You need permission to create resources in it. If your class provides a resource group, use that group and its permitted region.
4. For a fresh group, search **Resource groups** at the top, click **Resource groups → Create**, select your subscription and enter **rg-traffic-fines-demo**. Under **Region**, choose a permitted region that offers Windows Functions Consumption and API Management Consumption, for example **East US** if allowed. The template uses this group's region for every resource. Click **Review + create → Create**. Use a dedicated group so cleanup is simple.

## 2. Deploy both services, the database and the gateway

1. In the portal search bar type **Deploy a custom template**. Select the matching service. You can also open [Custom deployment](https://portal.azure.com/#create/Microsoft.Template).
2. Click **Build your own template in the editor**.
3. Click **Load file**. In the file picker, open **traffic-fines → infra → azuredeploy.json**, then click **Open**. You should see JSON that mentions **contactEmail**. If Load file is unavailable, open that file in a text editor, copy all its text, and replace all the text in the portal editor.
4. Click **Save** below the editor. On **Custom deployment**, select the subscription and **rg-traffic-fines-demo**. Check the region displayed. In **Contact Email**, type your email address for Azure service notices.
5. Click **Review + create**. Review the summary, then click **Create**. The template requests two Windows Consumption Function Apps, a shared Y1 plan, a Standard LRS storage account with a **CaseEvents** table, and an API Management Consumption instance. The template also installs both JavaScript functions. Azure generates the resource names and resolves its storage key during deployment.
6. Leave this tab open. Click **Deployment details** to see each resource's progress. Work through section 3 in another tab while Azure runs.
7. When the page says **Your deployment is complete**, click **Go to resource group → Overview → Refresh**. Look for **tf-lookup-…**, **tf-log-…**, **tf-gw-…**, and **tfdata…**. The suffix is generated for your resource group. Take a cropped screenshot of the resource list.
8. If deployment shows **Failed**, click the failed resource under **Deployment details → Operation details**. A policy/region or quota error requires an allowed region or quota for that SKU. Use a fresh dedicated group in an allowed region if necessary, then review the original group for partial resources. For **MissingSubscriptionRegistration**, go to **Subscriptions → your subscription → Resource providers**, search for the named provider (Microsoft.Web, Microsoft.Storage or Microsoft.ApiManagement), select **Register**, wait for **Registered**, then reopen **Resource group → Deployments → failed deployment → Redeploy**. A class-managed subscription may require the instructor to register it.

## 3. Put the source in GitHub while Azure runs

1. Sign in to [GitHub](https://github.com/). Click **+** in the top-right corner, then **New repository**.
2. Choose your account under **Owner**. Name it **serverless-egovernance-azure**. Use your course's required visibility. If you select **Private**, your evaluator needs repository access.
3. Leave **Add a README**, **.gitignore**, and **license** unset because the project includes its README. Click **Create repository**.
4. On the empty repository page, click **uploading an existing file**. Open the extracted **traffic-fines** folder in Finder or File Explorer. Select the README and all four folders **inside** it, and drag them together into the browser upload area. This preserves the folder paths. Upload the extracted contents, not the ZIP.
5. Wait until the list includes **README.md**, **infra/azuredeploy.json**, and the two separate **services/.../index.js** files. Enter **Add traffic fine microservices proof of concept** as the commit message. Click **Commit changes**.
6. Go to the **Code** tab. Scroll down and confirm the README shows the architecture diagram. Click its cost analysis link and confirm the table opens. Save the repository URL for submission.

## 4. Connect the gateway to each function

1. In Azure open **Resource groups → rg-traffic-fines-demo → tf-gw-…**. Check **Overview** for an online/succeeded service. In its left menu expand **APIs** and click **APIs**.
2. Click **+ Add API** if needed. Under **Create from Azure resource**, choose **Function App**. Click **Browse**. If a second picker titled **Configure required settings** appears, click **Select** there.
3. Select **tf-lookup-…** and click **Select**. Tick the function **lookup** and click **Select** again.
4. Set **Display name** to **Fine Lookup**, **Name** to **fine-lookup** if editable, and **API URL suffix** to **fines**. Switch to **Full** if necessary to see these fields. Use HTTPS. Keep **Subscription required** enabled. If the form asks for a product, pick an existing subscribed product if available. The portal administrator can also test using the built-in all-APIs subscription.
5. Click **Create**. Open **Fine Lookup** and check that it lists a **GET** operation ending in **/lookup**.
6. Click **+ Add API → Function App → Browse** again. Select **tf-log-…**, tick **events**, and click **Select**. Enter **Case Log** as the display name, **case-log** as the name, and **cases** as the suffix. Keep the same subscription requirement. Click **Create**.
7. Open **Case Log** and look for a **POST** operation ending in **/events**. The two external paths should now be **/fines/lookup** and **/cases/events**. Azure's import creates the backend keys automatically. [Microsoft's function import guide](https://learn.microsoft.com/en-us/azure/api-management/import-function-app-as-api)

## 5. Run the live demo and capture evidence

1. In API Management select **APIs → Fine Lookup → Test**. Select **GET lookup**. In **Query parameters**, click **+ Add parameter** if needed. For the name type **violation**. For the value type **PARKING**. Leave the automatically supplied subscription key in place.
2. Click **Send**. Scroll to **HTTP response**. Expect **200 OK** and this body. Crop the response area for your first test screenshot. The status 200 means the request succeeded. The amount 200 is the fictional price.

   ```json
   {"code":"PARKING","amount":200,"currency":"INR"}
   ```

3. Change **PARKING** to **SIGNAL** and send again. Expect **500** in the amount field with HTTP status **200**. Change the value to **UNKNOWN** and send once more. Expect HTTP **400** with a message listing the two supported codes.
4. Select **APIs → Case Log → Test → POST events**. Under **Headers** add **Content-Type** with value **application/json** if the header is absent. Find **Request body** and choose **Raw** if the console offers a mode. Paste exactly:

   ```json
   {"caseId":"DEMO-001","eventId":"VIEW-001"}
   ```

5. Click **Send**. The first submission for this ID pair should return **201 Created** and a body containing **"recorded":"created"**. Capture the response. Send the same request again. Expect **200 OK** and **"recorded":"already exists"**. For another first-write demonstration use **VIEW-002**. The pair of IDs acts as the unique address of the row.
6. In a second Azure tab open **Resource groups → rg-traffic-fines-demo → tfdata… → Storage browser → Tables → CaseEvents**. Depending on the portal layout, expand **Tables** and click the **CaseEvents** name. Click **Refresh** or **Query** to load rows. If offered an authentication method, choose **Access key** when your account has permission to list keys. For Entra authentication you need a table data role such as **Storage Table Data Reader**.
7. Find **PartitionKey = DEMO-001**, **RowKey = VIEW-001**, and **EventType = FINE_VIEWED**. Azure supplies the **Timestamp**. Capture the row. Showing a matching database row after the second request proves persistence and duplicate handling.
8. Save the four cropped images as **resources.png**, **lookup.png**, **case-created.png**, and **table-row.png**. On GitHub open the **evidence** folder, click **Add file → Upload files**, drag in the images, then **Commit changes**. Crop or mask keys, request headers containing secrets, subscription identifiers and personal details.

## If a test is blocked

| Symptom | Next clicks |
|---|---|
| Gateway still provisioning near the deadline | Open **Resource group → tf-lookup-… → Overview → Functions → lookup → Code + Test → Test/Run**. Select GET and add the same query parameter. In **tf-log-… → events → Code + Test → Test/Run**, select POST, add the JSON content type and body from step 5. Choose a function key in the test panel if prompted. Run and capture the results and table row. Label these as direct Function App tests and record the gateway status accurately. Finish gateway tests when ready. |
| APIM returns 401 | Open **APIs → Subscriptions** in the gateway. Confirm an active all-APIs or appropriate product subscription. In **Test**, select that subscription or enter its primary key in the **Ocp-Apim-Subscription-Key** header. Keep it private. If direct tests work and the backend returns 401, check that the function was imported using the **Function App** tile and the generated backend key is still valid. |
| 404 | Select the operation in **Test** to generate the URL. Check the suffix in the API's **Settings** tab and the HTTP method in **Design**. |
| Logger returns 400 | Use uppercase synthetic IDs with hyphens, straight double quotes, and the JSON content type. |
| Logger returns 503 | Check **CaseEvents** exists in the expected account. Open **tf-log-… → Settings → Environment variables** and check the names TABLE_ACCOUNT, TABLE_ENDPOINT and TABLE_KEY exist. Keep values hidden. Check the template deployment for failures and retry the same event after recovery. |
| Table access denied | If allowed, switch Storage browser authentication to **Access key**. Otherwise ask the lab administrator for table data read access. A successful write from the logger and your personal browser read use different credentials. |

## 6. Submit and clean up

1. Reopen the GitHub root. Check the diagram renders, each code link works, the TCO page opens, and the evidence folder shows your own screenshots. Submit the repository's main page URL. For a private repository, open **Settings → Collaborators → Add people** and grant your evaluator access as your course requires.
2. If the evaluator requires a live demo, leave resources in place through grading. Once finished, go to **Azure portal → Resource groups → rg-traffic-fines-demo → Overview**. Check the group contains only this exercise, click **Delete resource group**, type its exact name, and confirm. This removes the demo and its stored rows. For a shared class group ask its owner about cleanup.
