import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sentence_transformers import SentenceTransformer
import networkx as nx
from typing import List, Dict, Any, Optional, Tuple
import logging
from sqlalchemy.orm import Session
from ..models.skill import Skill, UserSkill, SkillAssessment
from ..models.user import User
from ..core.exceptions import AIProcessingException
import json

logger = logging.getLogger(__name__)


class SkillAnalyzer:
    """AI-powered skill analysis and assessment service."""
    
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.skill_embeddings = {}
        self.skill_graph = nx.DiGraph()
        
    def analyze_user_skills(self, user: User, user_skills: List[UserSkill], db: Session) -> Dict[str, Any]:
        """Comprehensive analysis of user's skills and learning patterns."""
        try:
            analysis = {
                'skill_profile': self._create_skill_profile(user_skills),
                'skill_gaps': self._identify_skill_gaps(user_skills, user),
                'learning_patterns': self._analyze_learning_patterns(user_skills),
                'career_alignment': self._analyze_career_alignment(user_skills, user),
                'recommendations': self._generate_skill_recommendations(user_skills, user),
                'competency_matrix': self._create_competency_matrix(user_skills),
                'skill_relationships': self._analyze_skill_relationships(user_skills),
                'market_relevance': self._analyze_market_relevance(user_skills),
                'learning_velocity': self._calculate_learning_velocity(user_skills),
                'strength_areas': self._identify_strength_areas(user_skills),
                'improvement_areas': self._identify_improvement_areas(user_skills)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing user skills: {e}")
            raise AIProcessingException(
                model="SkillAnalyzer",
                operation="analyze_user_skills",
                error=str(e)
            )
    
    def assess_skill_proficiency(self, user_id: str, skill_id: str, assessment_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Assess user's proficiency in a specific skill using AI."""
        try:
            # Get skill and user information
            skill = db.query(Skill).filter(Skill.id == skill_id).first()
            user = db.query(User).filter(User.id == user_id).first()
            
            if not skill or not user:
                raise ValueError("Skill or user not found")
            
            # Analyze assessment responses
            proficiency_score = self._calculate_proficiency_score(assessment_data)
            confidence_level = self._calculate_confidence_level(assessment_data)
            knowledge_depth = self._analyze_knowledge_depth(assessment_data, skill)
            practical_application = self._assess_practical_application(assessment_data)
            
            # Generate detailed feedback
            feedback = self._generate_assessment_feedback(
                assessment_data, proficiency_score, skill
            )
            
            # Identify areas for improvement
            improvement_areas = self._identify_improvement_areas(assessment_data, skill)
            
            # Generate learning recommendations
            recommendations = self._generate_learning_recommendations(
                proficiency_score, improvement_areas, skill, user
            )
            
            return {
                'proficiency_score': proficiency_score,
                'confidence_level': confidence_level,
                'knowledge_depth': knowledge_depth,
                'practical_application': practical_application,
                'feedback': feedback,
                'improvement_areas': improvement_areas,
                'recommendations': recommendations,
                'assessment_metadata': {
                    'skill_name': skill.name,
                    'assessment_type': assessment_data.get('type', 'general'),
                    'total_questions': len(assessment_data.get('questions', [])),
                    'completion_time': assessment_data.get('completion_time', 0)
                }
            }
            
        except Exception as e:
            logger.error(f"Error assessing skill proficiency: {e}")
            raise AIProcessingException(
                model="SkillAnalyzer",
                operation="assess_skill_proficiency",
                error=str(e)
            )
    
    def analyze_skill_relationships(self, skills: List[Skill]) -> Dict[str, Any]:
        """Analyze relationships and dependencies between skills."""
        try:
            # Create skill embeddings
            skill_texts = [f"{skill.name} {skill.description or ''} {skill.long_description or ''}" for skill in skills]
            embeddings = self.model.encode(skill_texts)
            
            # Calculate similarity matrix
            similarity_matrix = cosine_similarity(embeddings)
            
            # Build skill graph
            self._build_skill_graph(skills, similarity_matrix)
            
            # Analyze clusters
            clusters = self._identify_skill_clusters(embeddings)
            
            # Find skill dependencies
            dependencies = self._find_skill_dependencies(skills)
            
            # Analyze skill hierarchies
            hierarchies = self._analyze_skill_hierarchies(skills)
            
            return {
                'similarity_matrix': similarity_matrix.tolist(),
                'clusters': clusters,
                'dependencies': dependencies,
                'hierarchies': hierarchies,
                'centrality_scores': self._calculate_centrality_scores(),
                'skill_paths': self._find_optimal_skill_paths()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing skill relationships: {e}")
            raise AIProcessingException(
                model="SkillAnalyzer",
                operation="analyze_skill_relationships",
                error=str(e)
            )
    
    def predict_skill_development(self, user_skills: List[UserSkill], target_skills: List[str], time_horizon: int) -> Dict[str, Any]:
        """Predict skill development trajectory and time to proficiency."""
        try:
            predictions = {}
            
            for target_skill in target_skills:
                # Analyze current skill level
                current_level = self._get_current_skill_level(user_skills, target_skill)
                
                # Predict learning curve
                learning_curve = self._predict_learning_curve(
                    current_level, target_skill, time_horizon
                )
                
                # Estimate time to proficiency
                time_to_proficiency = self._estimate_time_to_proficiency(
                    current_level, target_skill, user_skills
                )
                
                # Predict skill growth rate
                growth_rate = self._predict_skill_growth_rate(
                    user_skills, target_skill
                )
                
                predictions[target_skill] = {
                    'current_level': current_level,
                    'learning_curve': learning_curve,
                    'time_to_proficiency': time_to_proficiency,
                    'growth_rate': growth_rate,
                    'milestones': self._predict_skill_milestones(
                        current_level, target_skill, time_horizon
                    ),
                    'confidence_interval': self._calculate_prediction_confidence(
                        user_skills, target_skill
                    )
                }
            
            return {
                'predictions': predictions,
                'overall_trajectory': self._analyze_overall_trajectory(predictions),
                'optimization_suggestions': self._generate_optimization_suggestions(predictions)
            }
            
        except Exception as e:
            logger.error(f"Error predicting skill development: {e}")
            raise AIProcessingException(
                model="SkillAnalyzer",
                operation="predict_skill_development",
                error=str(e)
            )
    
    def _create_skill_profile(self, user_skills: List[UserSkill]) -> Dict[str, Any]:
        """Create a comprehensive skill profile for the user."""
        profile = {
            'total_skills': len(user_skills),
            'skill_distribution': {},
            'proficiency_levels': {},
            'experience_years': {},
            'learning_progress': {}
        }
        
        for user_skill in user_skills:
            skill_name = user_skill.skill.name
            profile['skill_distribution'][skill_name] = {
                'proficiency': user_skill.proficiency_level,
                'confidence': user_skill.confidence_level,
                'experience': user_skill.experience_years,
                'time_spent': user_skill.time_spent_learning,
                'resources_completed': user_skill.resources_completed,
                'projects_completed': user_skill.projects_completed
            }
        
        return profile
    
    def _identify_skill_gaps(self, user_skills: List[UserSkill], user: User) -> List[Dict[str, Any]]:
        """Identify skill gaps based on user's career goals and current skills."""
        gaps = []
        
        # Analyze career goals
        career_goals = user.career_goals or []
        current_role = user.current_role
        target_skills = self._get_target_skills_for_career(career_goals, current_role)
        
        # Compare with current skills
        current_skill_names = {us.skill.name for us in user_skills}
        
        for target_skill in target_skills:
            if target_skill['name'] not in current_skill_names:
                gaps.append({
                    'skill_name': target_skill['name'],
                    'importance': target_skill['importance'],
                    'gap_size': 'high',
                    'priority': target_skill['priority'],
                    'estimated_time': target_skill['estimated_time']
                })
            else:
                # Check if skill level is sufficient
                user_skill = next(us for us in user_skills if us.skill.name == target_skill['name'])
                if user_skill.proficiency_level < target_skill['required_level']:
                    gaps.append({
                        'skill_name': target_skill['name'],
                        'current_level': user_skill.proficiency_level,
                        'required_level': target_skill['required_level'],
                        'gap_size': 'medium',
                        'priority': target_skill['priority'],
                        'estimated_time': self._estimate_upskill_time(
                            user_skill.proficiency_level, target_skill['required_level']
                        )
                    })
        
        return sorted(gaps, key=lambda x: x['priority'], reverse=True)
    
    def _analyze_learning_patterns(self, user_skills: List[UserSkill]) -> Dict[str, Any]:
        """Analyze user's learning patterns and preferences."""
        patterns = {
            'learning_velocity': {},
            'preferred_difficulty': {},
            'learning_efficiency': {},
            'retention_patterns': {},
            'engagement_patterns': {}
        }
        
        for user_skill in user_skills:
            skill_name = user_skill.skill.name
            
            # Calculate learning velocity
            if user_skill.time_spent_learning > 0:
                patterns['learning_velocity'][skill_name] = (
                    user_skill.proficiency_level / (user_skill.time_spent_learning / 60)
                )
            
            # Analyze learning efficiency
            if user_skill.resources_completed > 0:
                patterns['learning_efficiency'][skill_name] = (
                    user_skill.proficiency_level / user_skill.resources_completed
                )
        
        return patterns
    
    def _analyze_career_alignment(self, user_skills: List[UserSkill], user: User) -> Dict[str, Any]:
        """Analyze how well user's skills align with their career goals."""
        alignment = {
            'overall_alignment': 0.0,
            'skill_alignment': {},
            'market_demand': {},
            'salary_potential': {},
            'career_progression': {}
        }
        
        career_goals = user.career_goals or []
        current_role = user.current_role
        
        for user_skill in user_skills:
            skill_name = user_skill.skill.name
            skill = user_skill.skill
            
            # Calculate alignment with career goals
            goal_alignment = self._calculate_goal_alignment(skill, career_goals)
            market_demand = skill.demand_level
            salary_impact = skill.salary_impact
            
            alignment['skill_alignment'][skill_name] = {
                'goal_alignment': goal_alignment,
                'market_demand': market_demand,
                'salary_impact': salary_impact,
                'proficiency': user_skill.proficiency_level
            }
        
        # Calculate overall alignment
        if alignment['skill_alignment']:
            alignment['overall_alignment'] = np.mean([
                skill_data['goal_alignment'] * skill_data['proficiency']
                for skill_data in alignment['skill_alignment'].values()
            ])
        
        return alignment
    
    def _generate_skill_recommendations(self, user_skills: List[UserSkill], user: User) -> List[Dict[str, Any]]:
        """Generate personalized skill recommendations."""
        recommendations = []
        
        # Get skill gaps
        gaps = self._identify_skill_gaps(user_skills, user)
        
        # Get market trends
        market_trends = self._get_market_trends()
        
        # Generate recommendations based on gaps and trends
        for gap in gaps[:10]:  # Top 10 gaps
            recommendation = {
                'skill_name': gap['skill_name'],
                'reason': f"Identified as a skill gap for your career goals",
                'priority': gap['priority'],
                'estimated_time': gap['estimated_time'],
                'market_demand': market_trends.get(gap['skill_name'], 'medium'),
                'learning_path': self._suggest_learning_path(gap['skill_name']),
                'resources': self._suggest_resources(gap['skill_name'])
            }
            recommendations.append(recommendation)
        
        return recommendations
    
    def _create_competency_matrix(self, user_skills: List[UserSkill]) -> Dict[str, Any]:
        """Create a competency matrix showing skill levels across different domains."""
        matrix = {
            'technical_skills': {},
            'soft_skills': {},
            'domain_skills': {},
            'tool_skills': {}
        }
        
        for user_skill in user_skills:
            skill = user_skill.skill
            skill_type = skill.skill_type
            
            if skill_type == 'technical':
                matrix['technical_skills'][skill.name] = user_skill.proficiency_level
            elif skill_type == 'soft':
                matrix['soft_skills'][skill.name] = user_skill.proficiency_level
            elif skill_type == 'domain':
                matrix['domain_skills'][skill.name] = user_skill.proficiency_level
            elif skill_type == 'tool':
                matrix['tool_skills'][skill.name] = user_skill.proficiency_level
        
        return matrix
    
    def _calculate_proficiency_score(self, assessment_data: Dict[str, Any]) -> float:
        """Calculate proficiency score from assessment data."""
        questions = assessment_data.get('questions', [])
        answers = assessment_data.get('answers', {})
        correct_answers = assessment_data.get('correct_answers', {})
        
        if not questions:
            return 0.0
        
        correct_count = 0
        total_weight = 0
        
        for question in questions:
            question_id = question.get('id')
            weight = question.get('weight', 1.0)
            
            if question_id in answers and question_id in correct_answers:
                if answers[question_id] == correct_answers[question_id]:
                    correct_count += weight
            
            total_weight += weight
        
        return correct_count / total_weight if total_weight > 0 else 0.0
    
    def _calculate_confidence_level(self, assessment_data: Dict[str, Any]) -> float:
        """Calculate confidence level based on assessment patterns."""
        # Analyze response patterns, time taken, consistency
        # This is a simplified implementation
        return 0.8  # Placeholder
    
    def _analyze_knowledge_depth(self, assessment_data: Dict[str, Any], skill: Skill) -> Dict[str, Any]:
        """Analyze the depth of knowledge demonstrated in the assessment."""
        return {
            'conceptual_understanding': 0.7,
            'practical_application': 0.6,
            'problem_solving': 0.8,
            'critical_thinking': 0.5
        }
    
    def _assess_practical_application(self, assessment_data: Dict[str, Any]) -> float:
        """Assess practical application of skills."""
        # Analyze practical questions, coding challenges, etc.
        return 0.75  # Placeholder
    
    def _generate_assessment_feedback(self, assessment_data: Dict[str, Any], proficiency_score: float, skill: Skill) -> Dict[str, Any]:
        """Generate detailed feedback based on assessment results."""
        feedback = {
            'overall_performance': self._get_performance_level(proficiency_score),
            'strengths': self._identify_strengths(assessment_data),
            'weaknesses': self._identify_weaknesses(assessment_data),
            'specific_feedback': self._generate_specific_feedback(assessment_data),
            'improvement_suggestions': self._generate_improvement_suggestions(proficiency_score, skill)
        }
        
        return feedback
    
    def _get_performance_level(self, score: float) -> str:
        """Get performance level based on score."""
        if score >= 0.9:
            return "Excellent"
        elif score >= 0.8:
            return "Very Good"
        elif score >= 0.7:
            return "Good"
        elif score >= 0.6:
            return "Satisfactory"
        else:
            return "Needs Improvement"
    
    def _identify_strengths(self, assessment_data: Dict[str, Any]) -> List[str]:
        """Identify areas of strength from assessment."""
        # Analyze correct answers and identify patterns
        return ["Strong conceptual understanding", "Good problem-solving skills"]
    
    def _identify_weaknesses(self, assessment_data: Dict[str, Any]) -> List[str]:
        """Identify areas of weakness from assessment."""
        # Analyze incorrect answers and identify patterns
        return ["Needs improvement in practical application", "Could benefit from more hands-on practice"]
    
    def _generate_specific_feedback(self, assessment_data: Dict[str, Any]) -> List[str]:
        """Generate specific feedback for each question/area."""
        return [
            "You demonstrated excellent understanding of core concepts",
            "Consider practicing more with real-world applications",
            "Your problem-solving approach shows good analytical thinking"
        ]
    
    def _generate_improvement_suggestions(self, proficiency_score: float, skill: Skill) -> List[str]:
        """Generate specific improvement suggestions."""
        suggestions = []
        
        if proficiency_score < 0.7:
            suggestions.append(f"Focus on fundamental concepts of {skill.name}")
            suggestions.append("Complete more practice exercises")
            suggestions.append("Seek additional learning resources")
        
        if proficiency_score < 0.5:
            suggestions.append("Consider taking a beginner course")
            suggestions.append("Practice with simple projects")
        
        return suggestions
    
    def _get_target_skills_for_career(self, career_goals: List[str], current_role: str) -> List[Dict[str, Any]]:
        """Get target skills for specific career goals."""
        # This would typically query a skills database or use ML models
        # Simplified implementation
        return [
            {
                'name': 'Python Programming',
                'importance': 'high',
                'priority': 1,
                'required_level': 0.8,
                'estimated_time': 40
            },
            {
                'name': 'Machine Learning',
                'importance': 'high',
                'priority': 2,
                'required_level': 0.7,
                'estimated_time': 60
            }
        ]
    
    def _estimate_upskill_time(self, current_level: float, target_level: float) -> int:
        """Estimate time needed to upskill from current to target level."""
        level_diff = target_level - current_level
        # Rough estimation: 20 hours per 0.1 level improvement
        return int(level_diff * 200)
    
    def _get_market_trends(self) -> Dict[str, str]:
        """Get current market trends for skills."""
        # This would typically fetch from external APIs or databases
        return {
            'Python Programming': 'high',
            'Machine Learning': 'very_high',
            'Data Science': 'high',
            'Web Development': 'medium'
        }
    
    def _suggest_learning_path(self, skill_name: str) -> List[str]:
        """Suggest learning path for a specific skill."""
        # This would typically query the learning path database
        return ["Beginner Course", "Intermediate Projects", "Advanced Concepts"]
    
    def _suggest_resources(self, skill_name: str) -> List[str]:
        """Suggest learning resources for a specific skill."""
        # This would typically query the resources database
        return ["Online Course", "Documentation", "Practice Projects"]
    
    def _build_skill_graph(self, skills: List[Skill], similarity_matrix: np.ndarray):
        """Build a graph representation of skill relationships."""
        for i, skill in enumerate(skills):
            self.skill_graph.add_node(skill.name, skill=skill)
            
            for j, other_skill in enumerate(skills):
                if i != j and similarity_matrix[i][j] > 0.5:  # Threshold
                    self.skill_graph.add_edge(
                        skill.name, other_skill.name,
                        weight=similarity_matrix[i][j]
                    )
    
    def _identify_skill_clusters(self, embeddings: np.ndarray) -> List[List[int]]:
        """Identify clusters of related skills."""
        # Use K-means clustering
        n_clusters = min(5, len(embeddings))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(embeddings)
        
        # Group skills by cluster
        cluster_groups = [[] for _ in range(n_clusters)]
        for i, cluster_id in enumerate(clusters):
            cluster_groups[cluster_id].append(i)
        
        return cluster_groups
    
    def _find_skill_dependencies(self, skills: List[Skill]) -> Dict[str, List[str]]:
        """Find skill dependencies based on prerequisites."""
        dependencies = {}
        
        for skill in skills:
            if skill.prerequisites:
                dependencies[skill.name] = skill.prerequisites
        
        return dependencies
    
    def _analyze_skill_hierarchies(self, skills: List[Skill]) -> Dict[str, Any]:
        """Analyze skill hierarchies and levels."""
        hierarchies = {
            'foundational': [],
            'intermediate': [],
            'advanced': [],
            'expert': []
        }
        
        for skill in skills:
            if skill.difficulty_level == 'beginner':
                hierarchies['foundational'].append(skill.name)
            elif skill.difficulty_level == 'intermediate':
                hierarchies['intermediate'].append(skill.name)
            elif skill.difficulty_level == 'advanced':
                hierarchies['advanced'].append(skill.name)
            elif skill.difficulty_level == 'expert':
                hierarchies['expert'].append(skill.name)
        
        return hierarchies
    
    def _calculate_centrality_scores(self) -> Dict[str, float]:
        """Calculate centrality scores for skills in the graph."""
        centrality = nx.degree_centrality(self.skill_graph)
        return centrality
    
    def _find_optimal_skill_paths(self) -> List[List[str]]:
        """Find optimal learning paths through the skill graph."""
        # Use graph algorithms to find optimal paths
        paths = []
        
        # Find shortest paths between important skills
        important_skills = [node for node, data in self.skill_graph.nodes(data=True) 
                          if data.get('skill', {}).demand_level in ['high', 'very_high']]
        
        for i, skill1 in enumerate(important_skills):
            for skill2 in important_skills[i+1:]:
                try:
                    path = nx.shortest_path(self.skill_graph, skill1, skill2, weight='weight')
                    paths.append(path)
                except nx.NetworkXNoPath:
                    continue
        
        return paths[:10]  # Return top 10 paths 