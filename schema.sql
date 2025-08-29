
-- Create a new table specifically for ServiceNow incident data.
CREATE TABLE IF NOT EXISTS servicenow_incidents (
    -- 'number' is the unique incident ID, making it a perfect primary key.
    "number" VARCHAR(255) PRIMARY KEY,

    -- 'TEXT' type is used for descriptions that can be of variable and potentially long length.
    short_description TEXT,

    -- 'VARCHAR' is suitable for names and category fields.
    caller VARCHAR(255),
    category VARCHAR(255),
    state VARCHAR(255),
    priority VARCHAR(255),

    -- 'TIMESTAMP' is the appropriate data type for storing date and time information.
    created_on TIMESTAMP,
    updated_on TIMESTAMP,

    -- This field automatically records when the incident data was inserted into this database.
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);