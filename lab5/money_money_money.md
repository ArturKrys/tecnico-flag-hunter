# Challenge `Money, money, money!` writeup

- **Vulnerability**: What type of vulnerability is being exploited
    SQL Injection (specifically Piggy-backed queries attack type)
- **Where**: Where is the vulnerability present
    `/profile` endpoint - bio textarea field  
- **Impact**: What results of exploiting this vulnerability
    Allows modifying the tokens column to meet the 59542 token jackpot threshold, but this type of atacks allow us to change anything about our profile
- **NOTE**: Any other observation
    The way we found out more how to atack this page was by inputing `'` on bio and we get this result
    ```
    (sqlite3.OperationalError) near "676767": syntax error [SQL: UPDATE user SET bio = ''' WHERE username = '676767'] (Background on this error at: https://sqlalche.me/e/14/e3q8)
    ```
    Which once again reveals a lot of information how to exploit

## Steps to reproduce

1. Create a user account as instructed (note: don't use a meaningful password)
2. Log in to the account and navigate to the profile page
3. In the bio textarea, enter the payload: `', tokens = '59542`
    The SQL query executed becomes:
    ```sql
    UPDATE user 
    SET age = [age_value], bio = '', tokens = '59542'
    WHERE username = '[username]'
    ```
    so on this injection we are:
    - Closing the bio string with `'`
    - Adding a new column assignment `, tokens = '59542`
4. Click the "Update profile" button
5. The jackpot condition is now satisfied, and the flag `SSof{...}` is displayed, compromises data integrity
