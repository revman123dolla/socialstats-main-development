# Social Media Tracking Demo

This repository holds the UI for SocialStats, a social media analytics dashboard. Follow the instructions below to get started.

## What You'll Need

1. [Git](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git)
1. [Docker](https://docs.docker.com/engine/install/)
1. [Homebrew](https://brew.sh/)
1. Python 3.11

## Steps

Ensure unixODBC is installed: `brew install unixodbc` then follow the steps below.

### Using Makefile:

1. Clone this repository:

        git clone https://vcs.house.gov/cao/hir/ds/public-sandbox/social-media-tracking.git

1. Switch into the new directory you just created:

        cd social-media-tracking

1. Run Flask using the House-provided node base image. We've included an easy-to-use Makefile. To create your app using `make`, run:

        make create

1. Run the Flask app locally using `make`:

        make dev

That's it! You now have a running Flask app. Open your browser and go to http://localhost:5000 to see the default page. The running app will be updated in your browser as you modify your code. 

### Without Makefile:

If you prefer not to use the Makefile, run these commands:

1. Clone this repository: 

        git clone https://vcs.house.gov/cao/hir/ds/public-sandbox/social-media-tracking.git

1. Switch into the new directory you just created:

        cd social-media-tracking

1. Run the Flask app using the House-provided node base image:

        docker build -t flask-app .

        docker run -p 5000:5000 flask-app

You now have a running Flask app!

## GitLab

This would be a good time to set up your version control for your new project in GitLab. To set up a new project:

1. First, remove the git configuration for the starter-kit repo from your project's repository:

        rm -rf .git

1. Next, ensure that your local git is configured to use `development` as the default branch name:

        git config --global init.defaultBranch development

1. Then, initialize a new git project in your project's directory:

        git init

1. Commit your current changes:

        git commit -m "Initialize project using Starter Kit Flask"

1. Finally, push your code to a new repository in GitLab:

        git push --set-upstream https://vcs.house.gov/<<your username>>/$(git rev-parse --show-toplevel | xargs basename).git $(git rev-parse --abbrev-ref HEAD)

## Makefile Commands

Several useful commands are included in the Makefile for the Flask starter kit:

* **make create**: Create a new container andbuild a new docker image.
* **make init**: Build a new docker image.
* **make shell**: Run BASH in the docker image.
* **make dev**: Start the Flask app in a docker container.
* **make clean**: Remove python files.
* **make test**: Run pytests.

## App Structure

* `/` -> Home - Landing page prompts user to sign in. App uses Microsoft Identity Platform for Python to authenticate users with Azure. Upon successful authentication, users will be routed to /view (unless they have access to 2+ offices/committees, in which case they will first be prompted to select one to view on this landing page).

* `/view` -> Dashboard or Leadership View - depending on the user's permissions, loads an office/committee dashboard OR the Leadership View page. Office/Committee dashboards include all tracked social media metrics for their tracked accounts. Leadership View page is only visible to admin users - it displays all tracked Member Offices and Committees in a table sortable by follower count and allows admin users to view all profiles as if they were viewing with the office/committee access. 

* `/rankings` -> Top 100 - displays the top 100 accounts, sortable by social media service or 'all'. Includes both member offices and committees. Visible to all users. 


## How it works

**Data Retrieval**: Office and Committee social media handles are retrieved from a manually-compiled list and stored in the database created for SocialStats. The SocialBlade API is called for each of these handles, and the API response is stored in the tables. User data is then manipulated and ranked then rewritten to additional tables for easy retrieval and display on the dashboard. The SocialBlade API is called daily through a script managed by a scheduled GitLab pipeline in the [Social Media Data Importer repository](https://vcs.house.gov/cao/hir/ds/applications/smd/social-media-data-importer.git).

**Authentication**: uses a user's tokens containing user groups upon login. These tokens are compared to a user group table within the SocialStats database, which was created by using the office ID or committee identification retrieved from the Clerk API. 

**Data Validation**: The Clerk API is used to validate accumulated information about a Member Office or Committee, including party affiliation, active status, and user group identification.  

## Structure

### Architecture Diagram

![ArchitectureDiagram](/src/static/images/Architecture.jpg)

### Entity Relationship Diagram

![Database Structure](/src/static/images/structure.png)

![ERD](src/static/images/erd.png)

### ERD Summary

1. **DimMember**:
   * PK: `member_id`
   * Purpose: Holds profile information for each Congress member.
   * Relationships:
      * Is referenced by **FactDailyData**(`member_id`)
      * Is referenced by **DimUserGroups**(`member_id`)

1. **FactDailyData**:
   * PK: `daily_id`
   * Purpose: Stores member's daily information for one platform.
   * Relationships:
      * Foreign Key: `member_id` refers to **DimMember**(`member_id`)
      * Is referenced by **DimMediaIG**(`daily_id`)
      * Is referenced by **DimDailyChanges**(`daily_id`)

1. **DimDailyChanges**:
   * PK: None
   * Purpose: Stores the change in followers and media counts for a member's platform over time.
   * Relationships:
      * Foreign Key: `daily_id` refers to **FactDailyData**(`daily_id`)

1. **DimMediaIG**:
   * PK: None
   * Purpose: Contains detailed statistics for Instagram posts associated with daily data entries.
   * Relationships:
      * Foreign Key: `daily_id` refers to **FactDailyData**(`daily_id`)

1. **DimUserGroups**:
   * PK: `district_code`
   * Purpose: Represents the user groups used for authentication/authorization.
   * Relationships:
      * Foreign Key: `member_id` refers to **DimMember**(`member_id`)

### Updates

Last Updated: 26 Feb 2024