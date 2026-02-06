# Team Collaboration Workflow - NutriPlot AI Development

## Overview: Multi-Person Development Strategy

This document provides a comprehensive workflow for four developers working simultaneously on NutriPlot AI without interfering with each other's progress. The strategy balances independence—allowing each person to work without constant coordination—with integration—ensuring all pieces come together into a functional system.

---

## The Fundamental Problem of Multi-Person Development

When multiple developers work on a single codebase, several problems arise:

**Conflicting Changes**: Two people modify the same file simultaneously, creating conflicts that must be manually resolved.

**Breaking Dependencies**: Person 1 changes an API endpoint's response format, but Person 0 (Frontend) doesn't know and their UI breaks.

**Environment Inconsistencies**: Code works on Person 3's machine but fails on Person 2's machine due to different Python versions or dependencies.

**Integration Delays**: Everyone works independently for weeks, then attempts to combine everything and discovers nothing works together.

Your workflow strategy must address each of these problems systematically.

---

## Version Control Strategy - Git and GitHub

### Why Git is Non-Negotiable

Git is the industry-standard distributed version control system. You mentioned uncertainty about GitHub, but there is no superior alternative for team collaboration. The alternatives (GitLab, Bitbucket) use the same Git technology with different hosting.

Git solves the conflicting changes problem by maintaining a complete history of every change, allowing intelligent merging of simultaneous modifications, and providing mechanisms to resolve conflicts when automatic merging fails.

### Repository Structure and Initialization

One person (ideally Person 0 - Frontend Lead) should initialize the repository and push the initial structure to GitHub.

Create a GitHub repository named "nutriplot-ai" with these initial directories:

```
nutriplot-ai/
├── frontend/          # Person 0's React application
├── backend/           # Person 1's FastAPI application  
├── database/          # Person 2's schema migrations and scripts
├── ml-model/          # Person 3's training notebooks and model files
├── docs/              # Shared documentation
└── .gitignore         # Specifies files Git should ignore
```

This directory structure provides clear ownership boundaries. Each person primarily works in their designated directory, dramatically reducing file conflicts.

### Critical .gitignore Configuration

Create a .gitignore file that prevents committing files that should not be tracked:

**Environment files**: .env containing secret keys and database credentials. Each person maintains their own .env file locally that is never committed.

**Dependencies**: node_modules/ for frontend, venv/ or __pycache__/ for Python. These are regenerated from package manifests, not committed directly.

**Build artifacts**: frontend/dist/, backend/*.pyc. These are generated outputs, not source code.

**Large model files**: Initially commit the trained model, but for subsequent iterations, use Git LFS (Large File Storage) to avoid repository bloat.

**IDE configuration**: .vscode/, .idea/. Different team members use different editors and shouldn't impose configurations on others.

---

## Branching Strategy - Feature Branch Workflow

### The Main Branch - Protected Production Code

Your main branch (formerly called master) represents production-ready code. This branch should always be in a deployable state. 

Configure GitHub to protect the main branch with these rules:

**Require pull request reviews**: No one can push directly to main. All changes must go through pull requests reviewed by at least one other team member.

**Require status checks**: Automated tests must pass before merging.

**Require branches to be up to date**: Before merging, the branch must include the latest main branch changes.

### Personal Development Branches

Each person works on feature branches named according to a clear convention:

Person 0 (Frontend): feature/frontend-map-component, feature/frontend-camera-capture

Person 1 (Backend): feature/backend-auth-endpoints, feature/backend-field-api

Person 2 (Database): feature/database-postgis-schema, feature/database-storage-setup

Person 3 (ML): feature/ml-model-training, feature/ml-inference-integration

The naming convention should be: feature/[component]-[description]

### Branch Creation and Workflow

Before starting new work, each person should:

Step 1: Ensure their local main branch is current: git checkout main && git pull origin main

Step 2: Create a new branch from main: git checkout -b feature/frontend-map-component

Step 3: Work on that branch, committing changes regularly (multiple times per day, not once per week).

Step 4: Push the branch to GitHub: git push origin feature/frontend-map-component

Step 5: When the feature is complete and tested, open a pull request on GitHub for team review.

Step 6: After approval and passing tests, merge the pull request into main.

Step 7: Delete the feature branch (GitHub offers a button to do this automatically after merging).

Step 8: Locally switch back to main and pull the updated code: git checkout main && git pull origin main

### Handling Merge Conflicts

Conflicts occur when two branches modify the same lines of the same file. Git cannot automatically determine which version to keep.

When Git indicates a conflict during merge or pull, it marks the conflicting sections in the file:

```
<<<<<<< HEAD
Your code
=======
Their code
>>>>>>> branch-name
```

To resolve:

Step 1: Open the file and examine both versions.

Step 2: Decide which to keep, or manually combine them.

Step 3: Delete the conflict markers (<<<, ===, >>>).

Step 4: Test that the resolved code works.

Step 5: Mark as resolved: git add [filename]

Step 6: Complete the merge: git commit

---

## Development Environment Standardization

### Frontend Environment (Person 0)

**Node.js version**: Specify exact version using .nvmrc file. All team members must use the same version to ensure dependencies behave identically. Recommended: Node.js 18 LTS.

**Package manager**: Standardize on npm or yarn, not both. Document the choice in README. Use package-lock.json (npm) or yarn.lock to ensure identical dependency trees.

**Environment variables**: Create .env.example listing required variables with dummy values. Each developer copies this to .env and fills in real values.

### Backend Environment (Person 1)

**Python version**: Specify exact version in runtime.txt or README. Use Python 3.10+ for all team members.

**Virtual environment**: Each developer creates a local venv: python -m venv venv

**Dependency management**: Maintain requirements.txt with pinned versions. After installing new packages, update it: pip freeze > requirements.txt

**Environment variables**: Same .env.example strategy as frontend.

### Database Environment (Person 2)

**PostgreSQL version**: Use PostgreSQL 14 or 15. Version differences can cause schema compatibility issues.

**Supabase approach**: If using Supabase, each developer should have their own Supabase project for development. Production uses a shared project that only designated team members can modify.

**Database migrations**: Use Alembic to version control schema changes. Migrations are committed to Git, ensuring everyone's database evolves identically.

### ML Environment (Person 3)

**Python version**: Same as backend.

**TensorFlow version**: Pin exact version in requirements.txt.

**Training environment**: Google Colab is standardized, eliminating local environment issues during training.

**Model files**: Commit the .h5 model file to Git initially. For large models, use Git LFS or store in cloud storage and commit only the URL.

---

## Communication and Coordination Protocols

### Daily Standups (Asynchronous or Synchronous)

Each person posts a daily update (can be text in a Slack/Discord channel, doesn't require video call):

**What did I accomplish yesterday?**

**What will I work on today?**

**Do I have any blockers or dependencies on others?**

This takes 5 minutes per person but prevents situation where someone is blocked for days without others knowing.

### Dependency Declaration

When your work depends on someone else's incomplete work, declare this explicitly:

"I need Person 1's authentication API endpoints before I can integrate login in the frontend. Current blocker."

This allows prioritization—Person 1 knows their auth work is blocking others and should be prioritized.

### API Contract Documentation

Person 1 (Backend) must document API endpoints BEFORE implementing them. Create an api-contract.md file specifying:

**Endpoint URLs**: POST /api/fields

**Request format**: JSON schema with example

**Response format**: JSON schema with example

**Error responses**: What error codes and messages can occur

Person 0 (Frontend) and Person 1 (Backend) review this together before implementation begins. This prevents the situation where backend builds an API and frontend discovers it doesn't meet their needs.

### Database Schema Review

Person 2 (Database) must get approval from Person 1 (Backend) and Person 3 (ML) before finalizing schema. Backend needs to query this schema efficiently; ML needs to store model metadata. Catching design issues before implementation saves days of rework.

---

## Integration Testing Strategy

### Integration Points That Need Testing

**Frontend ↔ Backend**: Can the React app successfully call API endpoints and handle responses?

**Backend ↔ Database**: Can the FastAPI app correctly query PostGIS geometries?

**Backend ↔ ML Model**: Can the API successfully load the model and perform inference?

**Frontend ↔ Object Storage**: Can uploaded images be retrieved and displayed?

### Continuous Integration (CI) Pipeline

Set up GitHub Actions to automatically test code when pull requests are opened:

**Frontend CI**: Run npm test and npm run build to verify the app builds without errors.

**Backend CI**: Run pytest suite to verify API endpoints work correctly.

**Database CI**: Run migration tests to verify schema changes apply successfully.

**Integration CI**: Run end-to-end tests that exercise the complete workflow from frontend through backend to database.

Create .github/workflows/ci.yml to configure this automation.

### Local Integration Testing

Each person should be able to run the entire stack locally for integration testing:

Step 1: Frontend developer runs backend API locally (even though it's not their code).

Step 2: Backend developer runs frontend locally to test their API with real UI.

This requires each component to be easily runnable with minimal setup. Person 1 should provide a backend/README.md with clear instructions: "Run python -m uvicorn main:app --reload"

---

## Deployment Strategy

### Development Environment

Use a shared development server (can be a free tier Heroku/Railway deployment) that automatically deploys the main branch. This gives everyone a live environment to test integration without running everything locally.

### Staging Environment

Before deploying to production (if you create a public-facing version), deploy to a staging environment that mirrors production configuration. This catches environment-specific issues.

### Production Environment

Only deploy from the main branch after all tests pass and at least two team members approve the changes.

---

## Code Review Process

### Pull Request Template

Create .github/pull_request_template.md that provides a checklist for every PR:

```
## What does this PR do?
[Description of changes]

## How to test
[Step-by-step instructions for reviewer]

## Checklist
- [ ] Tests pass locally
- [ ] No console errors
- [ ] Code follows project style guide
- [ ] Documentation updated if needed
- [ ] Environment variables added to .env.example if needed
```

### Review Assignment

When opening a PR, assign a specific reviewer:

Frontend PRs: Reviewed by Backend developer to verify API usage is correct.

Backend PRs: Reviewed by Frontend developer to verify API meets their needs.

Database PRs: Reviewed by Backend developer to verify schema is queryable.

ML PRs: Reviewed by Backend developer to verify integration interface works.

### Review Standards

Reviewers should check:

**Correctness**: Does the code do what it claims?

**Completeness**: Are there edge cases not handled?

**Clarity**: Would another developer understand this code in 6 months?

**Testing**: Are there tests covering the new functionality?

Reviewers can request changes, which blocks merging until addressed.

---

## Handling Disputes and Decisions

### Technical Disagreements

When two people disagree on technical approach (e.g., "Should we use Redux or Context API?"), use this process:

Step 1: Each person writes a brief argument (200 words) for their approach.

Step 2: Both proposals are shared with the team.

Step 3: Team votes or designated technical lead decides.

Step 4: Decision is documented in docs/decisions/ with reasoning.

Step 5: Team commits to the decision and doesn't relitigate.

---

## Time Management and Scope

### Parallel vs Sequential Work

Identify which tasks can happen simultaneously vs which are sequential dependencies:

**Parallel (can start immediately)**:
- Person 0: Frontend component UI design
- Person 2: Database schema creation
- Person 3: ML model training

**Sequential (has dependencies)**:
- Person 1: Backend API (needs database schema from Person 2)
- Person 0: API integration (needs endpoints from Person 1)
- Person 1: ML integration (needs trained model from Person 3)

Create a visual dependency chart showing these relationships so everyone understands the critical path.

### Milestone Planning

Break project into 2-week milestones:

**Milestone 1**: Infrastructure setup - Git repo, database created, frontend scaffolded, model training started.

**Milestone 2**: Core features - Backend API endpoints, frontend mapping, model trained and exported.

**Milestone 3**: Integration - Everything connected and working end-to-end.

**Milestone 4**: Polish - Bug fixes, performance optimization, documentation.

Hold milestone review meetings where each person demos their work.

---

## Documentation Requirements

Each person maintains documentation in their component's README:

**Setup instructions**: How to run this component locally.

**Architecture overview**: High-level explanation of how the code is organized.

**Key decisions**: Why certain approaches were chosen.

**Known issues**: Problems that exist but haven't been fixed yet.

Additionally, maintain a root-level README that explains how to run the entire application and how the pieces fit together.

---

## Backup and Disaster Recovery

### Code Backup

Git with GitHub provides automatic code backup. As long as code is pushed to GitHub daily, loss of a local machine doesn't cause data loss.

### Database Backup

Person 2 configures automated daily database backups through Supabase.

### Credentials Management

Never commit credentials to Git. Use a shared password manager (1Password, Bitwarden, LastPass) to securely share database URLs, API keys, etc.

---

## Conclusion: The Workflow in Practice

Each developer's daily routine:

**Morning**: Pull latest main branch, read team updates, identify today's task.

**During work**: Commit changes frequently (every 30-60 minutes), push to feature branch at least once per day.

**Before ending**: Post update on progress, push all work to GitHub.

**When task complete**: Open pull request, assign reviewer, address feedback.

**At least once per day**: Pull main branch changes to stay synchronized.

This workflow creates a sustainable, conflict-minimizing development process where four people can work efficiently while maintaining code quality and integration.
