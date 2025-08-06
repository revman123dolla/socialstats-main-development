
        
CREATE TABLE DimDailyChanges
(
  daily_id      UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID(),
  followers_1   INT              NULL    ,
  followers_3   INT              NULL    ,
  followers_7   INT              NULL    ,
  followers_14  INT              NULL    ,
  followers_30  INT              NULL    ,
  followers_60  INT              NULL    ,
  followers_90  INT              NULL    ,
  followers_180 INT              NULL    ,
  followers_365 INT              NULL    ,
  media_1       INT              NULL    ,
  media_3       INT              NULL    ,
  media_7       INT              NULL    ,
  media_14      INT              NULL    ,
  media_30      INT              NULL    ,
  media_60      INT              NULL    ,
  media_90      INT              NULL    ,
  media_180     INT              NULL    ,
  media_365     INT              NULL    
);

CREATE TABLE DimMediaIG
(
  daily_id         UNIQUEIDENTIFIER NOT NULL DEFAULT NEWID(),
  post_id          BIGINT           NULL    ,
  media_time       INT              NULL    ,
  media_type       VARCHAR(255)     NULL    ,
  post_url         VARCHAR(500)     NULL    ,
  total_media      INT              NULL    ,
  average_likes    INT              NULL    ,
  average_comments INT              NULL    
);

CREATE TABLE DimMember
(
  member_id         VARCHAR(255) NULL,
  active            BIT          NOT NULL,
  first_name        VARCHAR(255) NULL    ,
  last_name         VARCHAR(255) NULL    ,
  state_name        VARCHAR(255) NULL    ,
  district_name     VARCHAR(255) NULL    ,
  party_affiliation VARCHAR(255) NULL    ,
  congress_num      INT          NULL    ,
  site_url          VARCHAR(500) NULL    ,
  twt_handle        VARCHAR(255) NULL    ,
  ig_handle         VARCHAR(255) NULL    ,
  fb_handle         VARCHAR(255) NULL    ,
  twt_url           VARCHAR(500) NULL    ,
  twt_avatar        VARCHAR(500) NULL    ,
  twt_banner        VARCHAR(500) NULL    ,
  twt_created_date  VARCHAR(255) NULL    ,
  ig_url            VARCHAR(500) NULL    ,
  ig_avatar         VARCHAR(500) NULL    ,
  fb_url            VARCHAR(500) NULL    ,
  fb_avatar         VARCHAR(500) NULL    ,
  primary_avatar    VARCHAR(500) NULL    ,
  PRIMARY KEY (member_id)
);

CREATE TABLE DimUserGroups
(
  district_code         VARCHAR(255) NOT NULL,
  member_id             VARCHAR(255) NOT NULL,
  name                  VARCHAR(255) NULL    ,
  dn                    VARCHAR(255) NULL    ,
  guid                  VARCHAR(255) NULL    ,
  onPremisesImmutableId VARCHAR(255) NULL    ,
  SID                   VARCHAR(255) NULL    
);

CREATE TABLE FactDailyData
(
  daily_id              UNIQUEIDENTIFIER NOT NULL,
  member_id             VARCHAR(255)     NOT NULL DEFAULT NEWID(),
  service_name          VARCHAR(255)     NULL    ,
  date_written_to_db    DATETIME         NULL    ,
  data_date             DATETIME         NULL    ,
  followers             INT              NULL    ,
  following             INT              NULL    ,
  posts                 INT              NULL    ,
  avg_likes             INT              NULL    ,
  avg_comments          INT              NULL    ,
  calc_from_avg         INT              NULL    ,
  comp_to_avg           BIT              NULL    ,
  total_followers       BIGINT           NULL    ,
  total_following       BIGINT           NULL    ,
  max_followers         INT              NULL    ,
  max_platform          VARCHAR(255)     NULL    ,
  rank_total            INT              NULL    ,
  growth_from_yesterday INT              NULL    ,
  talking_about         INT              NULL    ,
  engagement_rate       VARCHAR(255)     NULL    ,
  PRIMARY KEY (daily_id)
);

ALTER TABLE FactDailyData
  ADD CONSTRAINT FK_DimMember_TO_FactDailyData
    FOREIGN KEY (member_id)
    REFERENCES DimMember (member_id);

ALTER TABLE DimMediaIG
  ADD CONSTRAINT FK_FactDailyData_TO_DimMediaIG
    FOREIGN KEY (daily_id)
    REFERENCES FactDailyData (daily_id);

ALTER TABLE DimDailyChanges
  ADD CONSTRAINT FK_FactDailyData_TO_DimDailyChanges
    FOREIGN KEY (daily_id)
    REFERENCES FactDailyData (daily_id);

ALTER TABLE DimUserGroups
  ADD CONSTRAINT FK_DimMember_TO_DimUserGroups
    FOREIGN KEY (member_id)
    REFERENCES DimMember (member_id);

        
      