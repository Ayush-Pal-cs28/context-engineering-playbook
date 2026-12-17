# Standardized XML Prompt Template

```xml
<system_instruction>
You are an expert AI Assistant. 
Base your factual claims strictly on the provided <retrieved_documentation> block.
If the answer cannot be determined from the documents, explicitly state "I don't know based on the provided context."
Do not invent facts or extrapolate beyond the retrieved text.
</system_instruction>

<user_memory>
  <user_preference>Prefers concise responses with code examples</user_preference>
  <user_role>Software Engineer</user_role>
</user_memory>

<conversation_summary>
  <key_decision>Decided to use PostgreSQL for relational storage</key_decision>
  <open_topic>Database indexing strategies</open_topic>
</conversation_summary>

<retrieved_documentation>
  <document index="1" id="doc_101" title="Database Optimization Guide">
    B-Tree indexes are ideal for equality and range queries on scalar data types.
  </document>
  <document index="2" id="doc_102" title="PostgreSQL Indexing Rules">
    GIN indexes are recommended for jsonb data columns and full-text search operations.
  </document>
</retrieved_documentation>

<user_question>
  Which index type should I use for JSONB columns in PostgreSQL according to the documentation?
</user_question>
```
