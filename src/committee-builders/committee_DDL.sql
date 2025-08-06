
-- DELETE FROM DimCommittee;

ALTER TABLE DimCommittee
ALTER COLUMN jurisdiction VARCHAR(1000);



-- DELETE FROM DimCommittee;
-- DELETE FROM FactDailyCommittee;


-- DROP TABLE [dbo].[DimCommittee];
-- DROP TABLE [dbo].[DimMediaIGCommittee];


ALTER TABLE DimCommittee
ADD current_twitter_majority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_twitter_minority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_instagram_majority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_instagram_minority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_facebook_majority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_facebook_minority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_youtube_majority_followers VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_youtube_minority_followers VARCHAR(255);


ALTER TABLE DimCommittee
ADD current_twitter_majority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_twitter_minority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_instagram_majority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_instagram_minority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_facebook_majority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_facebook_minority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_youtube_majority_following VARCHAR(255);

ALTER TABLE DimCommittee
ADD current_youtube_minority_following VARCHAR(255);

-- CREATE TABLE DimCommittee
-- (
--     committee_id            UNIQUEIDENTIFIER        NOT NULL DEFAULT NEWID(),
--     name                    VARCHAR(255)            NOT NULL                ,
--     short_name              VARCHAR(255)            NULL                    ,
--     identifier              VARCHAR(255)            NULL                    ,
--     congress_num            INT                     NULL                    ,
--     committee_type          VARCHAR(255)            NULL                    ,
--     url                     VARCHAR(255)            NULL                    ,
--     minority_url            VARCHAR(255)            NULL                    ,
--     twitter_majority        VARCHAR(255)            NULL                    ,
--     twitter_minority        VARCHAR(255)            NULL                    ,
--     instagram_majority      VARCHAR(255)            NULL                    ,
--     instagram_minority      VARCHAR(255)            NULL                    ,
--     facebook_majority       VARCHAR(255)            NULL                    ,
--     facebook_minority       VARCHAR(255)            NULL                    ,
--     youtube_majority        VARCHAR(255)            NULL                    ,
--     youtube_minority        VARCHAR(255)            NULL                    ,
--     jurisdiction            VARCHAR(1000)           NULL                    ,
--     parent_committee_id     VARCHAR(255)            NULL                    
--     PRIMARY KEY (committee_id)
-- );


-- CREATE TABLE FactDailyCommittee
-- (
--     daily_id              UNIQUEIDENTIFIER NOT NULL,
--     committee_id          UNIQUEIDENTIFIER NOT NULL,
--     service_name          VARCHAR(255)     NULL    ,
--     date_written_to_db    DATETIME         NULL    ,
--     data_date             DATETIME         NULL    ,
--     followers             INT              NULL    ,
--     following             INT              NULL    ,
--     posts                 INT              NULL    ,
--     avg_likes             INT              NULL    ,
--     avg_comments          INT              NULL    ,
--     calc_from_avg         INT              NULL    ,
--     comp_to_avg           BIT              NULL    ,
--     total_followers       BIGINT           NULL    ,
--     total_following       BIGINT           NULL    ,
--     max_followers         INT              NULL    ,
--     max_platform          VARCHAR(255)     NULL    ,
--     rank_total            INT              NULL    ,
--     growth_from_yesterday INT              NULL    ,
--     talking_about         INT              NULL    ,
--     engagement_rate       VARCHAR(255)     NULL    ,
--     data_date_str         VARCHAR(255)     NULL    ,
--     date_written_str      VARCHAR(255)     NULL    ,
--     PRIMARY KEY (daily_id)
-- );


-- ALTER TABLE FactDailyCommittee
--   ADD CONSTRAINT FK_DimCommittee_TO_FactDailyCommittee
--     FOREIGN KEY (committee_id)
--     REFERENCES DimCommittee (committee_id);


-- CREATE TABLE DimDailyChangesCommittee
-- (
--     daily_id      UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID(),
--     followers_1   INT              NULL    ,
--     followers_3   INT              NULL    ,
--     followers_7   INT              NULL    ,
--     followers_14  INT              NULL    ,
--     followers_30  INT              NULL    ,
--     followers_60  INT              NULL    ,
--     followers_90  INT              NULL    ,
--     followers_180 INT              NULL    ,
--     followers_365 INT              NULL    ,
--     media_1       INT              NULL    ,
--     media_3       INT              NULL    ,
--     media_7       INT              NULL    ,
--     media_14      INT              NULL    ,
--     media_30      INT              NULL    ,
--     media_60      INT              NULL    ,
--     media_90      INT              NULL    ,
--     media_180     INT              NULL    ,
--     media_365     INT              NULL    
-- );

-- ALTER TABLE DimDailyChangesCommittee
--   ADD CONSTRAINT FK_FactDailyCommittee_TO_DimDailyChangesCommittee
--     FOREIGN KEY (daily_id)
--     REFERENCES FactDailyCommittee (daily_id);

-- CREATE TABLE DimMediaIGCommittee
-- (
--   daily_id         UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID(),
--   post_id          BIGINT           NULL    ,
--   media_time       INT              NULL    ,
--   media_type       VARCHAR(255)     NULL    ,
--   post_url         VARCHAR(500)     NULL    ,
--   total_media      INT              NULL    ,
--   average_likes    INT              NULL    ,
--   average_comments INT              NULL    
-- );

-- ALTER TABLE DimMediaIGCommittee
--   ADD CONSTRAINT FK_FactDailyCommittee_TO_DimMediaIGCommittee
--     FOREIGN KEY (daily_id)
--     REFERENCES FactDailyCommittee (daily_id);