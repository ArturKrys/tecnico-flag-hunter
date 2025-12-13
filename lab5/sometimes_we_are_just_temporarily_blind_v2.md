# Challenge `Sometimes we are just temporarily blind` writeup

- **Vulnerability:** What type of vulnerability is being exploited
  Blind SQL Injection (Inference-based SQL Injection)
- **Where:** Where is the vulnerability present
  `search` GET parameter of the web application
- **Impact:** What results of exploiting this vulnerability
  Allows extraction of the whole database even without direct output of the blogs

## Steps to reproduce

1. Cofnfirm if the names are the same as before:
  We are still using the same strategy `' AND ({condition}) --`.
  Since this exercise is so similar to the last one I confirmed manually on the site if:
    - The secret table still has the same name:
      condition = 
      ```sql
      EXISTS(SELECT 1 FROM sqlite_master WHERE type='table' AND name='super_s_sof_secrets')
      ```
    - super_s_sof_secrets still has the column called secret:
      condition = 
      ```sql
      EXISTS(SELECT 1 FROM pragma_table_info('super_s_sof_secrets') WHERE name = 'secret')
      ```

2. Use blind inference to:
  The idea is to create a script where we ask if a certain statement about the the table is true. The more we ask, the more we know about the database
  So we keep searching `' AND ({condition}) --` and see if it finds something

  - Extracting the content of the `secret` in `super_s_sof_secrets`
    ```sql
    column_name = 'secret'
    letter = A
    SUBSTR((SELECT column_name FROM super_s_sof_secrets LIMIT 1 OFFSET row), pos, 1) = letter
    ```

    Iterating through all letters, reveals the full contents of the column


3. Dump contents of the target table `super_s_sof_secrets` to recover the flag.

[(POC)](sometimes_we_are_just_temporarily_blind_v2.py)