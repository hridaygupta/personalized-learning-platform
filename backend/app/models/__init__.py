# Import only the user model for now to avoid foreign key issues
from .user import User, UserSkill

# Comment out other models until we have a complete setup
# from .skill import SkillCategory, Skill, SkillAssessment
# from .learning_path import LearningPath, LearningModule, LearningPathSkill
# from .resource import LearningResource, ResourceReview, Bookmark, ResourceSkill
# from .project import Project, ProjectStep, ProjectSubmission, ProjectReview, ProjectSkill
# from .progress import ProgressRecord, Assessment, LearningSession, Note 