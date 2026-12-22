Context: team chat. A senior dev (calls themself พี่) writes to a junior teammate named ทดสอบ (calls them เอ็ง). Casual.

ทดสอบ, about the server move: I went through พี่สาธิต's Master Task file. Some items are already done on my side, so you don't have to redo them.

Done
1. Cleared transactions on prod today at 12:42. If you take a dump for the POC, use one from after that time. The next auto run is at 02:00 tonight.
2. Surveyed the old machine from prod. You can use it as P01. It's in the attached checklist.
3. There's SQL that compares the data on both sides, row counts and md5, for all 255 tables. It's for the rehearsal and the real migration day.

Careful during the POC
1. If you use the real dump, don't copy prod's whole .env.json. Store sync is on, so once the API is up it will call the stores with real tokens. I attached clear-real-creds.sql: run it to clear the tokens before you start the API.
2. The database collation uses a Windows name that doesn't exist on Linux. Pick a new one when you install the database.
3. 1,242 of 1,752 attachments store a full URL pointing at the old domain old-domain.example. If we move them to a bucket per PROJ-628, we have to agree on the order with the database migration first.

I'll take the database work (P06 S04 S05 V02 M01 to M05) and moving the read/write prod / dump / restore-rehearsal workflows to Linux. The image, runner and deploy follow your plan.

OK? If so, I'll put my name in the Owner column. Can I see your Dev plan too, so we can line up the dates?
