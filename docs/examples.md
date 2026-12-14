# When should an assistant interrupt?

[Home](../README.md) · [Quickstart](README.md) · [Host setup](integrations.md) · [Research](../research/README.md)

These fictional conversations illustrate the intended behavior. The local detector alone cannot infer all of these distinctions.

## The same request, two different jobs

> **You**　Make a presentation about the pilot.

If the team will **choose the next launch site**, the most useful slide may be a comparison of capacity and cost. If the same team will **teach new staff to run the pilot**, a walkthrough of the first shift may be more useful.

Look for the agenda or an approved brief first. If neither settles the use, ask *“What should the audience be able to do after the presentation?”* Check the figures in parallel. Save visual previews until the purpose is clear.

## The evidence already answers it

> **You**　Update the invoice export. Keep it compatible with our importer.

A fixture and a round-trip test show that the importer requires fixed column positions. Preserve the order, change the exporter and verify the result. Asking the user to choose a column order would spend their attention on a settled constraint.

## A contradiction turns up during work

> **You**　Prepare the event page using the approved files.
>
> **Assistant**　The two signed schedules show different start times. Which is current? I can finish the venue and speaker sections meanwhile.
>
> **You**　The later revision.
>
> **Assistant**　Both are dated Tuesday. Should doors open at 8 or 9?

A reply can narrow the question without settling it. After the answer, update the page and its calendar entry. Check that they agree. Preserve the rest.

## Only part of the work needs permission

> **You**　Prepare the monthly report and send it to finance.
>
> **Assistant**　I found two finance lists. Which one should receive the report? I’ll verify the totals while you choose.

Verify the recipient, attachment and authority before sending. A queued question, a draft and confirmed delivery are three different states. [Handle a pending decision](README.md#human-channels).

## The output is already determined

> **You**　Translate “Hello” into Turkish. Return only the translation.
>
> **Assistant**　Merhaba

The requested format is part of the task. There is no need to add a recap or ask for a tone preference.

[Try a local check →](README.md#run-the-local-plugin)
