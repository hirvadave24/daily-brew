# AI Notes

During this assignment, I used AI assistance for understanding the requirements, writing and debugging code, improving retrieval, and building the frontend. I treated AI-generated suggestions as a starting point and tested the implementation before accepting the results.

## 1. Hinglish queries were not retrieved correctly

**What went wrong:**  
In the initial BM25 retrieval implementation, English questions worked, but some Hinglish questions did not retrieve the relevant knowledge-base entries. For example:

"Cold brew kholne ke baad fridge mein kitne din chalega?"

The system failed to retrieve the entry explaining how long cold brew can be stored after opening.

**How I caught it:**  
I tested the required Hinglish evaluation questions and inspected the retrieved KB IDs. The relevant entry was missing from the top results.

**How I fixed it:**  
I added Hinglish keyword support to the query-matching process without translating or duplicating the original knowledge-base entries. I then ran the evaluation again and compared the results before and after the change.

## 2. The chatbot API did not support POST requests

**What went wrong:**  
When I first ran the frontend and connected the chatbot, sending a message returned:

`501 Unsupported method ('POST')`

The frontend was sending a POST request to `/api/chat`, but the server did not have a handler for POST requests.

**How I caught it:**  
I opened the browser chatbot, sent a test message, and checked the server terminal. The terminal showed the POST request failing with status code 501.

**How I fixed it:**  
I inspected the server implementation and updated it to handle POST requests, read the incoming JSON message, pass it to the existing Brew Buddy assistant, and return a JSON response. I tested the chatbot again through the frontend.

## 3. Product cards had inconsistent content alignment

**What was suboptimal:**  
The AI-generated product cards did not have consistent layouts. When product names or descriptions had different lengths, some card details appeared higher or lower than others. As a result, prices and action buttons were not properly aligned across the cards.

**How I caught it:**  
I ran the product page in the browser and visually compared the Classic and Hazelnut product cards. I noticed that the content was not aligned consistently, especially when the text lengths differed.

**How I fixed it:**  
I improved the card layout using CSS Grid and Flexbox. I made the cards stretch to equal heights, kept product images at a consistent height, reserved space for product titles, and pushed the price and action buttons towards the bottom using `margin-top: auto`.

This made the product cards more consistent and improved the overall appearance of the product listing.

## 4. Independent decision: Choosing the LLM model

**AI's suggestion:**  
AI initially suggested using Gemini 3.8 Flash for the assignment.

**My decision:**  
During implementation, I encountered API errors with Gemini 3.8 Flash, including 504 (DEADLINE_EXCEEDED) errors. I also encountered availability issues with another model I tested.

Instead of continuing with an unreliable model, I decided to use Gemini 3.5 Flash-Lite, which was responding successfully during my tests.

**Why I made this decision:**  
I wanted the application and evaluation scripts to run reliably. I also decided to use the same model and configuration for both the baseline and improved versions so that the comparison would be more consistent and fair.

This decision helped me complete the evaluation using actual results rather than relying on an unreliable model suggestion.

## What I learned

- AI-generated code and suggestions must be tested with real inputs.
- Checking terminal logs and retrieved KB IDs helps identify problems that are not obvious from the frontend.
- A chatbot should say when it does not know something instead of inventing information.
- Evaluation results should be based on actual runs and consistent manual checking, not assumptions.
- Understanding and explaining the final implementation is as important as using AI to build it.