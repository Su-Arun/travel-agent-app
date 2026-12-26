# Amazon Connect chat handoff: manual setup walkthrough

**For:** the developer, building this by hand to learn Amazon Connect.
**Goes with:** `doc/2026-12-25-connect-handoff-design.md`
**Status:** steps to follow. Nothing here has been created in AWS yet.

Console menu names change from time to time. If a name below does not match what you see, look for the closest one and note the difference in the "Notes" section at the end. Each step ends with a check. Do not move on until the check passes.

Names to use (keep the `travel-agent-` prefix):

| Thing | Name |
|---|---|
| Instance alias | `travel-agent-dev-<your-initials>` (must be unique, lowercase, hyphens) |
| Queue | `travel-agent-travel-support` |
| Routing profile | `travel-agent-chat-agents` |
| Security profile | Start from the built-in `Agent` profile |
| Hours of operation | `travel-agent-hours-default` |
| Contact flow | `travel-agent-chat-handoff` |
| IAM policy | `travel-agent-connect-handoff` |

---

## Part 0: Before you start (about 20 minutes)

**0.1 Use an IAM user, not the root account.**
- Sign in as root only to set up the account and billing.
- If you do not already have an admin IAM user, create one, enable MFA on it, and sign in with it from now on.
- Check: you can sign in as the IAM user and see the console home page.

**0.2 Create a budget alarm at $10.**
- Open Billing and Cost Management, then Budgets. Create a budget with a monthly cost limit of $10, and an email alert at 80% and 100%.
- Check: the budget appears in the list with status "OK".

**0.3 Choose the region.**
- In the console, open the region menu at the top right.
- Open the Amazon Connect page and check which regions offer instances. Note whether **us-east-2 (Ohio)** is listed. If not, use **us-east-1 (N. Virginia)**.
- Write down the region. This answers decision D1 in the design. Also write your answer for D3 (30-day retention).
- Check: the region is recorded in the notes at the end of this file.

**0.4 Install and configure the AWS CLI (for checks later).**
- Install the AWS CLI v2 for Windows from the AWS website.
- Create access keys for your IAM user (IAM, Users, your user, Security credentials). Keep these secret. Do not put them in the repository.
- In a terminal, run `aws configure` and enter the keys, the region, and `json` as the output format.
- Check: `aws sts get-caller-identity` prints your account and user ARN.

---

## Part 1: Create the Connect instance (about 30 minutes)

**1.1 Start the instance.**
- Open Amazon Connect in the console, then choose to create an instance.
- Identity management: **Store users within Amazon Connect**.
- Administrator: create an admin user with a name you will remember, and a strong password. Enable MFA when offered.
- Access URL: choose `travel-agent-dev-<your-initials>`.
- Data storage: keep the defaults. Note where the call and chat recordings and transcripts are stored.
- Telephony: for this stage, leave telephony options off or unselected. Voice comes later.
- Data streaming and other optional features: leave off for now.
- Create the instance. This can take a few minutes.
- Check: the instance shows status "Active", and you can open its access URL and sign in as the admin user.

**1.2 Record the instance details.**
- From the instance page, copy the **Instance ARN** and the **Instance ID**. The ID is the last part of the ARN.
- Keep them in a notes file on your machine, not in the repository.
- Check: `aws connect list-instances --region <your-region>` shows your instance.

**1.3 Turn on chat for the instance.**
- In the instance settings, confirm that chat is enabled. Chat is on by default for new instances in most setups.
- Check: the instance settings page lists chat as enabled, or the chat flow type appears when you create a contact flow in Part 4.

---

## Part 2: Hours, queue, routing profile, and users (about 30 minutes)

**2.1 Hours of operation.**
- Users, then Routing, then Hours of operation. Add a new schedule named `travel-agent-hours-default`.
- For the test, use 00:00 to 23:59 every day, in your local time zone.
- Check: the schedule shows in the list.

**2.2 Queue.**
- Routing, then Queues. Add a queue named `travel-agent-travel-support`.
- Choose the hours schedule `travel-agent-hours-default`.
- Leave the outbound caller ID empty. It is only needed for voice.
- Check: the queue appears in the list and its status is enabled.

**2.3 Routing profile.**
- Users, then Routing profiles. Add a profile named `travel-agent-chat-agents`.
- Default outbound queue: `travel-agent-travel-support`.
- Add the queue `travel-agent-travel-support` to the profile, for **Chat**, with priority 1 and delay 0.
- Set the chat concurrency to 2. Leave voice concurrency at 0 for now.
- Check: the profile lists the queue for chat with concurrency 2.

**2.4 Security profile.**
- Users, then Security profiles. Use the built-in **Agent** profile for the test.
- Look at the permissions. Check that the agent can use the Agent Workspace and chat. Note what you see for the next design review.
- Check: the Agent profile exists and is noted.

**2.5 Create your agent user.**
- Users, then User management, then Add user.
- Username: your own. Email: your own address. Set a strong password and enable MFA.
- Routing profile: `travel-agent-chat-agents`. Security profile: Agent.
- Check: the user appears in the list, with the routing profile and security profile set.

---

## Part 3: Test the agent view (about 15 minutes)

**3.1 Open the agent workspace.**
- Sign in to the instance access URL as your agent user (not the admin user).
- Open the Agent Workspace (or the Contact Control Panel, depending on what the console offers).
- Set your status to **Available** for chat.
- Check: your status shows Available and you see no errors.

**3.2 Note the first limit.**
- Make a note of what you see when no contacts are waiting. This is the baseline for the test.

---

## Part 4: Build the handoff contact flow (about 45 minutes)

**4.1 Create the flow.**
- Routing, then Contact flows. Create a flow of the **Customer queue flow** type for chat, named `travel-agent-chat-handoff`.
- Check: the flow opens in the flow designer with a Start block.

**4.2 Add the blocks, in this order.**
The flow should read: start, check hours, set queue, transfer to queue, and a closed-hours message. Build it like this:

1. **Check hours of operation.** Choose `travel-agent-hours-default`.
   - Connect the **In hours** output to step 2.
   - Connect **Out of hours** to a **Play message** block that says: "Our team is not available right now. Please leave a note and we will reply later." Then **Disconnect**.
2. **Set working queue.** Choose `travel-agent-travel-support`.
   - Connect to the next block.
3. **Transfer to queue.** Choose `travel-agent-travel-support`.
   - Connect **Error** and **Queue full** outputs to a **Message** that says: "Sorry, no one is free right now. Please try again shortly." Then **Disconnect**.
   - Connect **Success** to a **Disconnect**.
4. **Disconnect** blocks as needed, so that no path is left open.

Notes:
- Tamil text is not added in the flow. The AI replies in Tamil; the flow messages stay in English for MVP. Add Tamil messages in a later change.
- Use the **Message** block for chat text.

**4.3 Save and publish.**
- Save, then publish the flow.
- Check: the flow shows "Published" with no validation errors.

**4.4 Copy the flow ID.**
- From the flow's page, copy the **Contact flow ID** (or the ARN, and take the last part).
- Add it to your notes file next to the instance ID.

**4.5 Test in the flow designer.**
- Use the flow's **Test** or **Test chat** option to run the flow.
- Check each path:
  - Hours open with an agent available: the chat reaches the agent view.
  - Hours closed: the closed message plays and the chat ends.
  - No agent available: the "no one is free" message plays and the chat ends.

---

## Part 5: Give the Travel Agent API access (about 30 minutes)

**5.1 Create an IAM policy.**
- IAM, Policies, Create policy, JSON. Paste the policy below, replacing the placeholders with your region, account ID, and instance ID.
- Name: `travel-agent-connect-handoff`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "StartHandoffChat",
      "Effect": "Allow",
      "Action": [
        "connect:StartChatContact"
      ],
      "Resource": "arn:aws:connect:<REGION>:<ACCOUNT_ID>:instance/<INSTANCE_ID>/contact/*"
    },
    {
      "Sid": "CreateParticipantConnection",
      "Effect": "Allow",
      "Action": [
        "connectparticipant:CreateParticipantConnection"
      ],
      "Resource": "*"
    }
  ]
}
```

- Check: the policy validates with no warnings. Confirm the action names against the Connect API reference before you use it in code. Some resource ARNs for participant actions differ, so verify.

**5.2 Attach it to a role or user for the API.**
- For local development only: attach the policy to a separate IAM user, `travel-agent-api-dev`. Create access keys for that user, and keep them in your local AWS profile, not in the repository.
- For EKS later: create an IAM role for the Travel Agent API pods, using Pod Identity, and attach the same policy. This is a later step.
- Check: `aws iam list-attached-user-policies --user-name travel-agent-api-dev` shows the policy.

**5.3 Make a test chat with the CLI.**
- Run this with the developer profile, using your IDs:

```
aws connect start-chat-contact --instance-id <INSTANCE_ID> --contact-flow-id <FLOW_ID> --participant-details DisplayName=TestUser --region <REGION>
```

- This starts a real chat contact and may be billed. Note the contact ID in the output.
- Check: the response includes `ContactId` and `ParticipantToken`. Then open the agent workspace and check that the chat appears in the queue.
- Note: the chat may need to be ended manually in the agent workspace.

---

## Part 6: Check the failure path (about 15 minutes)

- Set your agent status to **Offline**, then start a test chat.
- Check: the flow sends the "no one is free" message and ends the chat. Note the time it takes.
- Set your status back to **Available**.

---

## Part 7: Notes for the next stage

Before the Travel Agent API code is written:
- Confirm the instance ID, contact flow ID, region, and the 30-day retention decision. Record them in the notes below.
- Make sure your local `.env` file is in `.gitignore`. Check this in the repository before adding any IDs.
- Write down anything in the console that differed from this walkthrough.

### Notes (fill in)

| Item | Value |
|---|---|
| Region | |
| Instance alias | |
| Instance ID | |
| Queue ID | |
| Routing profile | |
| Contact flow ID | |
| Agent user | |
| Budget alarm set (date) | |
| Differences from this walkthrough | |
