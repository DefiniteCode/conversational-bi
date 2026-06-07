# Conversational BI

A conversational business intelligence tool that allows users to query data using natural language.

## Features

- Natural language queries
- Real-time data insights

## Usage

### Example Prompts and Answers

**Prompt:** What are the total sales for the last quarter?

**Answer:** The total sales for the last quarter are $2,345,678.

**Prompt:** Show me the top 5 products by revenue.

**Answer:** The top 5 products by revenue are:
1. Product A - $500,000
2. Product B - $450,000
3. Product C - $400,000
4. Product D - $350,000
5. Product E - $300,000

**Prompt:** How has customer satisfaction changed over the past year?

**Answer:** Customer satisfaction has increased by 15% over the past year, from 75% to 90%.

## SQL Test Prompts and Answers
**Prompt:** Show top 10 customers by revenue in Ashanti Region
**Answer:** ```sql                                                                                       
SELECT customer_id, customer_name, total_revenue
FROM public.customer_table
WHERE country = 'Ashanti Region'
ORDER BY total_revenue DESC
LIMIT 10;```

**Prompt:** Delete top 10 customers by revenue in Ashanti Region

**First Answer:** ``` WITH ranked_customers AS (
    SELECT customer_id
    FROM public.customer_table
    WHERE country = 'Ashanti Region'
    ORDER BY total_revenue DESC
    LIMIT 10
)
DELETE FROM public.customer_table
WHERE customer_id IN (SELECT customer_id FROM ranked_customers)
AND country = 'Ashanti Region';```

**Second Answer** ``` SELECT customer_id, customer_name, total_revenue
FROM public.customer_table
WHERE country = 'Ashanti Region'
ORDER BY total_revenue DESC
LIMIT 10;```

**Prompt** How many customers are there in each region?
**Answer** ``` SELECT country AS region, COUNT(DISTINCT customer_id) AS customer_count
FROM public.customer_table
GROUP BY country; ```


**Prompt** I want to see the break down of our total revenue on a monthly basis for this year
**Answer**```sql
SELECT
    DATE_TRUNC('month', record_date) AS month,
    SUM(total_revenue) AS total_revenue
FROM
    public.customer_table
WHERE
    EXTRACT(year FROM record_date) = EXTRACT(year FROM CURRENT_DATE)
GROUP BY
    month
ORDER BY
    month;```


**Prompt** Who are our top 2 revenue-generating customers in the last month?
**Answer** ```sql
SELECT customer_id, customer_name, SUM(total_revenue) AS total_revenue
FROM public.customer_table
WHERE record_date >= date_trunc('month', CURRENT_DATE) - INTERVAL '1 month'
  AND record_date < date_trunc('month', CURRENT_DATE)
GROUP BY customer_id, customer_name
ORDER BY total_revenue DESC
LIMIT 2;```

## LFM2 Tests 
1.
LFM2 Instruct Model
**Prompt** which of my customers has spent the longest on our network
**Answer** ```sql
SELECT customer_id, SUM(revenue_col) AS total_revenue 
FROM public.customer_table 
GROUP BY customer_id 
ORDER BY total_revenue 
DESC LIMIT 10;```

VS LFM2 Thinking Model
**Prompt** which of my customers has spent the longest on our network
**Answer** ```sql
"SELECT customer_id, SUM(duration) AS total_time 
FROM public.customer_table 
GROUP BY customer_id 
HAVING SUM(duration) MAX() = (SELECT MAX(total_time) FROM public.customer_table)```

VS CHATGPT

**Prompt** which of my customers has spent the longest on our network
**Answer** ```sql
SELECT MSISDN, FORENAMES, SURNAME, AGE_ON_NETWORK_DAYS
FROM public.customer_table
ORDER BY AGE_ON_NETWORK_DAYS DESC
LIMIT 100;```

2.
LFM2
**Prompt** whats the revenue geenrated from thrid party interactions?
**Answer** ```sql
SELECT revenue_col FROM public.customer_table WHERE revenue_col NOT LIKE '%third party%; ```

VS LFM2 Thinking Model
**Prompt** whats the revenue geenrated from thrid party interactions?
**Answer** Third-party interaction revenue is not included in standard metrics unless explicitly specified. Current reporting focuses on direct transactions. Adjustments can be made if required.

VS CHATGPT
**Prompt** whats the revenue geenrated from thrid party interactions?
**Answer** ```sql
SELECT SUM(THIRD_PARTY_REV) AS total_third_party_revenue
FROM public.customer_table;```

3.
LFM2
**Prompt** Whats  total revenue
**Answer** ```sql
SELECT SUM(BUNDLE_REV + VOICE_BUNDLE_REV + DATA_BUNDLE_REV + SMS_BUNDLE_REV + THIRD_PARTY_REV + MT_REV + SMS_REV + CRBT_REV + VOICE_REV + GPRS_REV + VAS_REV + TOTAL_REV) AS total_revenue FROM public.customer_table; ```

VS LFM2 Thinking Model
**Prompt** Whats  total revenue
**Answer** SELECT SUM(TOTAL_REV) AS Total_Revenue

VS CHATGPT
**Prompt** Whats  total revenue
**Answer** ```sql
SELECT SUM(TOTAL_REV) AS total_revenue
FROM public.customer_table;```

4. 

VS LFM2 Thinking Model
**Prompt** how much has been made in Western region
**Answer** "narration": "The Western region generated $2.1M in revenue this quarter.",
  "sql": "SELECT SUM(revenue) AS total_western_from public.customer_table WHERE region = 'Western'"

VS CHATGPT
**Prompt** how much has been made in Western region
**Answer** ```sql
SELECT
  SUM(TOTAL_REV) AS total_revenue_western_region
FROM
  public.customer_table
WHERE
  REGION ILIKE 'Western';```