import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error
import networkx as nx
from typing import List, Dict, Any, Optional, Tuple
import logging
from sqlalchemy.orm import Session
from ..models.learning_path import LearningPath, LearningModule, LearningPathSkill
from ..models.user import User, UserSkill
from ..models.skill import Skill
from ..core.exceptions import AIProcessingException
import json

logger = logging.getLogger(__name__)


class PathOptimizer:
    """AI-powered learning path optimization service."""
    
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.path_graph = nx.DiGraph()
        self.optimization_history = []
        
    def generate_optimal_path(self, user: User, target_skills: List[str], constraints: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Generate an optimal learning path for the user."""
        try:
            # Analyze user's current state
            user_profile = self._analyze_user_profile(user, db)
            
            # Get skill requirements
            skill_requirements = self._get_skill_requirements(target_skills, db)
            
            # Build optimization model
            optimization_model = self._build_optimization_model(user_profile, skill_requirements, constraints)
            
            # Generate optimal path
            optimal_path = self._optimize_path(optimization_model, constraints)
            
            # Validate and refine path
            refined_path = self._validate_and_refine_path(optimal_path, user_profile, constraints)
            
            # Calculate path metrics
            path_metrics = self._calculate_path_metrics(refined_path, user_profile)
            
            # Generate path explanation
            explanation = self._generate_path_explanation(refined_path, user_profile, constraints)
            
            return {
                'optimal_path': refined_path,
                'path_metrics': path_metrics,
                'explanation': explanation,
                'optimization_score': self._calculate_optimization_score(refined_path, user_profile),
                'confidence_level': self._calculate_confidence_level(refined_path),
                'alternative_paths': self._generate_alternative_paths(refined_path, user_profile, constraints)
            }
            
        except Exception as e:
            logger.error(f"Error generating optimal path: {e}")
            raise AIProcessingException(
                model="PathOptimizer",
                operation="generate_optimal_path",
                error=str(e)
            )
    
    def optimize_existing_path(self, learning_path: LearningPath, user: User, feedback: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Optimize an existing learning path based on user feedback and performance."""
        try:
            # Analyze current path performance
            current_performance = self._analyze_path_performance(learning_path, user, db)
            
            # Extract optimization signals from feedback
            optimization_signals = self._extract_optimization_signals(feedback, current_performance)
            
            # Generate optimization recommendations
            recommendations = self._generate_optimization_recommendations(
                learning_path, optimization_signals, user
            )
            
            # Apply optimizations
            optimized_path = self._apply_optimizations(learning_path, recommendations, user)
            
            # Validate optimizations
            validation_results = self._validate_optimizations(optimized_path, user)
            
            return {
                'optimized_path': optimized_path,
                'recommendations': recommendations,
                'validation_results': validation_results,
                'improvement_metrics': self._calculate_improvement_metrics(
                    learning_path, optimized_path, current_performance
                ),
                'optimization_explanation': self._explain_optimizations(recommendations)
            }
            
        except Exception as e:
            logger.error(f"Error optimizing existing path: {e}")
            raise AIProcessingException(
                model="PathOptimizer",
                operation="optimize_existing_path",
                error=str(e)
            )
    
    def adapt_path_dynamically(self, learning_path: LearningPath, user: User, performance_data: Dict[str, Any], db: Session) -> Dict[str, Any]:
        """Dynamically adapt learning path based on real-time performance data."""
        try:
            # Analyze performance patterns
            performance_patterns = self._analyze_performance_patterns(performance_data)
            
            # Identify adaptation triggers
            adaptation_triggers = self._identify_adaptation_triggers(performance_patterns, learning_path)
            
            # Generate adaptive modifications
            adaptive_modifications = self._generate_adaptive_modifications(
                learning_path, adaptation_triggers, user
            )
            
            # Apply adaptive changes
            adapted_path = self._apply_adaptive_changes(learning_path, adaptive_modifications)
            
            # Predict adaptation impact
            impact_prediction = self._predict_adaptation_impact(adapted_path, user)
            
            return {
                'adapted_path': adapted_path,
                'adaptation_triggers': adaptation_triggers,
                'modifications': adaptive_modifications,
                'impact_prediction': impact_prediction,
                'adaptation_reasoning': self._explain_adaptation_reasoning(adaptation_triggers)
            }
            
        except Exception as e:
            logger.error(f"Error adapting path dynamically: {e}")
            raise AIProcessingException(
                model="PathOptimizer",
                operation="adapt_path_dynamically",
                error=str(e)
            )
    
    def _analyze_user_profile(self, user: User, db: Session) -> Dict[str, Any]:
        """Analyze user's learning profile and preferences."""
        profile = {
            'learning_style': user.learning_style or {},
            'preferred_difficulty': user.preferred_difficulty,
            'preferred_pace': user.preferred_pace,
            'time_availability': user.time_availability,
            'current_skills': {},
            'learning_history': {},
            'performance_patterns': {},
            'motivation_factors': {},
            'constraints': {}
        }
        
        # Get user's current skills
        user_skills = db.query(UserSkill).filter(UserSkill.user_id == user.id).all()
        for user_skill in user_skills:
            profile['current_skills'][user_skill.skill.name] = {
                'proficiency': user_skill.proficiency_level,
                'confidence': user_skill.confidence_level,
                'experience': user_skill.experience_years
            }
        
        return profile
    
    def _get_skill_requirements(self, target_skills: List[str], db: Session) -> Dict[str, Any]:
        """Get detailed requirements for target skills."""
        requirements = {}
        
        for skill_name in target_skills:
            skill = db.query(Skill).filter(Skill.name == skill_name).first()
            if skill:
                requirements[skill_name] = {
                    'difficulty_level': skill.difficulty_level,
                    'estimated_hours': skill.estimated_hours,
                    'prerequisites': skill.prerequisites or [],
                    'related_skills': skill.related_skills or [],
                    'complexity_score': skill.complexity_score,
                    'demand_level': skill.demand_level
                }
        
        return requirements
    
    def _build_optimization_model(self, user_profile: Dict[str, Any], skill_requirements: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Build optimization model for path generation."""
        model = {
            'user_profile': user_profile,
            'skill_requirements': skill_requirements,
            'constraints': constraints,
            'optimization_objectives': self._define_optimization_objectives(constraints),
            'constraint_matrix': self._build_constraint_matrix(user_profile, skill_requirements, constraints),
            'objective_function': self._build_objective_function(user_profile, skill_requirements)
        }
        
        return model
    
    def _define_optimization_objectives(self, constraints: Dict[str, Any]) -> List[str]:
        """Define optimization objectives based on constraints."""
        objectives = []
        
        if constraints.get('minimize_time', False):
            objectives.append('time_minimization')
        
        if constraints.get('maximize_learning', False):
            objectives.append('learning_maximization')
        
        if constraints.get('balance_difficulty', False):
            objectives.append('difficulty_balancing')
        
        if constraints.get('prefer_free_resources', False):
            objectives.append('cost_minimization')
        
        return objectives
    
    def _build_constraint_matrix(self, user_profile: Dict[str, Any], skill_requirements: Dict[str, Any], constraints: Dict[str, Any]) -> np.ndarray:
        """Build constraint matrix for optimization."""
        # This is a simplified implementation
        # In practice, this would be more complex based on actual constraints
        n_skills = len(skill_requirements)
        constraint_matrix = np.zeros((n_skills, n_skills))
        
        # Add time constraints
        max_time = constraints.get('max_time_hours', 100)
        total_estimated_time = sum(req['estimated_hours'] for req in skill_requirements.values())
        
        if total_estimated_time > max_time:
            # Add time reduction constraints
            pass
        
        return constraint_matrix
    
    def _build_objective_function(self, user_profile: Dict[str, Any], skill_requirements: Dict[str, Any]) -> callable:
        """Build objective function for optimization."""
        def objective_function(path_sequence):
            # Calculate various objectives
            total_time = self._calculate_total_time(path_sequence, skill_requirements)
            learning_efficiency = self._calculate_learning_efficiency(path_sequence, user_profile)
            difficulty_balance = self._calculate_difficulty_balance(path_sequence, skill_requirements)
            cost = self._calculate_total_cost(path_sequence)
            
            # Weighted combination
            weights = {
                'time': 0.3,
                'efficiency': 0.4,
                'difficulty': 0.2,
                'cost': 0.1
            }
            
            score = (
                weights['time'] * (1 / (1 + total_time)) +
                weights['efficiency'] * learning_efficiency +
                weights['difficulty'] * difficulty_balance +
                weights['cost'] * (1 / (1 + cost))
            )
            
            return score
        
        return objective_function
    
    def _optimize_path(self, optimization_model: Dict[str, Any], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Optimize learning path using the built model."""
        # Use genetic algorithm or other optimization techniques
        # This is a simplified implementation
        
        skill_requirements = optimization_model['skill_requirements']
        objective_function = optimization_model['objective_function']
        
        # Generate candidate paths
        candidate_paths = self._generate_candidate_paths(skill_requirements, constraints)
        
        # Evaluate and select best path
        best_path = None
        best_score = -1
        
        for path in candidate_paths:
            score = objective_function(path)
            if score > best_score:
                best_score = score
                best_path = path
        
        return best_path or []
    
    def _generate_candidate_paths(self, skill_requirements: Dict[str, Any], constraints: Dict[str, Any]) -> List[List[Dict[str, Any]]]:
        """Generate candidate learning paths."""
        candidates = []
        
        # Generate different path variations
        skills = list(skill_requirements.keys())
        
        # Path 1: Sequential learning
        sequential_path = []
        for skill in skills:
            sequential_path.append({
                'skill': skill,
                'order': len(sequential_path),
                'estimated_time': skill_requirements[skill]['estimated_hours']
            })
        candidates.append(sequential_path)
        
        # Path 2: Parallel learning (where possible)
        parallel_path = self._generate_parallel_path(skills, skill_requirements)
        candidates.append(parallel_path)
        
        # Path 3: Difficulty-based ordering
        difficulty_path = self._generate_difficulty_based_path(skills, skill_requirements)
        candidates.append(difficulty_path)
        
        return candidates
    
    def _generate_parallel_path(self, skills: List[str], skill_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate a path with parallel skill learning."""
        # Group skills that can be learned in parallel
        parallel_groups = []
        current_group = []
        
        for skill in skills:
            # Check if skill can be learned in parallel with current group
            if self._can_learn_in_parallel(skill, current_group, skill_requirements):
                current_group.append(skill)
            else:
                if current_group:
                    parallel_groups.append(current_group)
                current_group = [skill]
        
        if current_group:
            parallel_groups.append(current_group)
        
        # Convert to path format
        path = []
        order = 0
        for group in parallel_groups:
            for skill in group:
                path.append({
                    'skill': skill,
                    'order': order,
                    'parallel_group': group,
                    'estimated_time': skill_requirements[skill]['estimated_hours']
                })
            order += 1
        
        return path
    
    def _can_learn_in_parallel(self, skill: str, current_group: List[str], skill_requirements: Dict[str, Any]) -> bool:
        """Check if a skill can be learned in parallel with current group."""
        # Check prerequisites
        skill_reqs = skill_requirements[skill]
        prerequisites = skill_reqs.get('prerequisites', [])
        
        # If skill has prerequisites, it can't be learned in parallel
        if prerequisites:
            return False
        
        # Check if current group is not too large
        if len(current_group) >= 3:  # Limit parallel learning to 3 skills
            return False
        
        return True
    
    def _generate_difficulty_based_path(self, skills: List[str], skill_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate path ordered by difficulty level."""
        # Sort skills by difficulty
        difficulty_order = ['beginner', 'intermediate', 'advanced', 'expert']
        
        sorted_skills = sorted(
            skills,
            key=lambda s: difficulty_order.index(skill_requirements[s]['difficulty_level'])
        )
        
        path = []
        for i, skill in enumerate(sorted_skills):
            path.append({
                'skill': skill,
                'order': i,
                'difficulty': skill_requirements[skill]['difficulty_level'],
                'estimated_time': skill_requirements[skill]['estimated_hours']
            })
        
        return path
    
    def _validate_and_refine_path(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Validate and refine the generated path."""
        refined_path = []
        
        for i, path_item in enumerate(path):
            # Validate against user constraints
            if self._validate_path_item(path_item, user_profile, constraints):
                refined_path.append(path_item)
            else:
                # Try to find alternative
                alternative = self._find_alternative_path_item(path_item, user_profile, constraints)
                if alternative:
                    refined_path.append(alternative)
        
        return refined_path
    
    def _validate_path_item(self, path_item: Dict[str, Any], user_profile: Dict[str, Any], constraints: Dict[str, Any]) -> bool:
        """Validate a path item against user constraints."""
        # Check time constraints
        if 'max_time_hours' in constraints:
            total_time = sum(item.get('estimated_time', 0) for item in path_item)
            if total_time > constraints['max_time_hours']:
                return False
        
        # Check difficulty constraints
        if 'max_difficulty' in constraints:
            if path_item.get('difficulty') == 'expert' and constraints['max_difficulty'] != 'expert':
                return False
        
        return True
    
    def _find_alternative_path_item(self, path_item: Dict[str, Any], user_profile: Dict[str, Any], constraints: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find alternative path item that meets constraints."""
        # This would typically search for alternative skills or resources
        # Simplified implementation
        return path_item
    
    def _calculate_path_metrics(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive metrics for the learning path."""
        metrics = {
            'total_time': sum(item.get('estimated_time', 0) for item in path),
            'total_skills': len(path),
            'difficulty_distribution': {},
            'learning_efficiency': self._calculate_learning_efficiency(path, user_profile),
            'cost_estimate': self._calculate_total_cost(path),
            'completion_probability': self._estimate_completion_probability(path, user_profile),
            'skill_coverage': self._calculate_skill_coverage(path),
            'prerequisite_satisfaction': self._check_prerequisite_satisfaction(path)
        }
        
        # Calculate difficulty distribution
        for item in path:
            difficulty = item.get('difficulty', 'intermediate')
            metrics['difficulty_distribution'][difficulty] = metrics['difficulty_distribution'].get(difficulty, 0) + 1
        
        return metrics
    
    def _calculate_learning_efficiency(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any]) -> float:
        """Calculate learning efficiency for the path."""
        # Consider user's learning style, pace, and preferences
        efficiency = 1.0
        
        # Adjust for learning style match
        learning_style = user_profile.get('learning_style', {})
        if learning_style:
            # Apply learning style adjustments
            pass
        
        # Adjust for pace preference
        preferred_pace = user_profile.get('preferred_pace', 'moderate')
        if preferred_pace == 'fast':
            efficiency *= 1.2
        elif preferred_pace == 'slow':
            efficiency *= 0.8
        
        return min(efficiency, 1.5)  # Cap at 1.5
    
    def _calculate_total_cost(self, path: List[Dict[str, Any]]) -> float:
        """Calculate total cost of the learning path."""
        # This would typically calculate costs of courses, resources, etc.
        return 0.0  # Simplified implementation
    
    def _estimate_completion_probability(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any]) -> float:
        """Estimate probability of path completion."""
        # Consider user's historical completion rates, time availability, etc.
        base_probability = 0.8
        
        # Adjust for time availability
        time_availability = user_profile.get('time_availability', 10)
        total_time = sum(item.get('estimated_time', 0) for item in path)
        
        if total_time > time_availability * 10:  # 10 weeks
            base_probability *= 0.7
        
        # Adjust for difficulty
        expert_skills = sum(1 for item in path if item.get('difficulty') == 'expert')
        if expert_skills > 2:
            base_probability *= 0.8
        
        return min(base_probability, 0.95)
    
    def _calculate_skill_coverage(self, path: List[Dict[str, Any]]) -> float:
        """Calculate how well the path covers the target skills."""
        # This would compare path skills with target skills
        return 1.0  # Simplified implementation
    
    def _check_prerequisite_satisfaction(self, path: List[Dict[str, Any]]) -> bool:
        """Check if all prerequisites are satisfied in the path."""
        # This would verify that prerequisites come before dependent skills
        return True  # Simplified implementation
    
    def _generate_path_explanation(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any], constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Generate explanation for why this path was chosen."""
        explanation = {
            'rationale': [],
            'key_factors': [],
            'constraints_addressed': [],
            'personalization_factors': []
        }
        
        # Add rationale
        explanation['rationale'].append("Path optimized for your learning preferences and constraints")
        
        # Add key factors
        if user_profile.get('preferred_difficulty'):
            explanation['key_factors'].append(f"Difficulty preference: {user_profile['preferred_difficulty']}")
        
        if user_profile.get('time_availability'):
            explanation['key_factors'].append(f"Time availability: {user_profile['time_availability']} hours/week")
        
        # Add constraints addressed
        for constraint, value in constraints.items():
            explanation['constraints_addressed'].append(f"{constraint}: {value}")
        
        # Add personalization factors
        if user_profile.get('learning_style'):
            explanation['personalization_factors'].append("Learning style adaptation")
        
        return explanation
    
    def _calculate_optimization_score(self, path: List[Dict[str, Any]], user_profile: Dict[str, Any]) -> float:
        """Calculate overall optimization score for the path."""
        # Combine various metrics into a single score
        efficiency = self._calculate_learning_efficiency(path, user_profile)
        completion_prob = self._estimate_completion_probability(path, user_profile)
        cost_efficiency = 1.0  # Simplified
        
        score = (efficiency * 0.4 + completion_prob * 0.4 + cost_efficiency * 0.2)
        return min(score, 1.0)
    
    def _calculate_confidence_level(self, path: List[Dict[str, Any]]) -> float:
        """Calculate confidence level in the path recommendation."""
        # Consider factors like data quality, user history, etc.
        confidence = 0.8
        
        # Adjust based on path complexity
        if len(path) > 10:
            confidence *= 0.9
        
        # Adjust based on user history availability
        # This would check if we have enough user data
        
        return min(confidence, 0.95)
    
    def _generate_alternative_paths(self, optimal_path: List[Dict[str, Any]], user_profile: Dict[str, Any], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate alternative learning paths."""
        alternatives = []
        
        # Alternative 1: Faster path (more intensive)
        fast_path = self._generate_fast_path(optimal_path, constraints)
        if fast_path:
            alternatives.append({
                'type': 'fast_track',
                'path': fast_path,
                'trade_offs': ['Higher intensity', 'Shorter duration', 'May be more challenging']
            })
        
        # Alternative 2: More comprehensive path
        comprehensive_path = self._generate_comprehensive_path(optimal_path, constraints)
        if comprehensive_path:
            alternatives.append({
                'type': 'comprehensive',
                'path': comprehensive_path,
                'trade_offs': ['More thorough', 'Longer duration', 'Better foundation']
            })
        
        # Alternative 3: Budget-friendly path
        budget_path = self._generate_budget_path(optimal_path, constraints)
        if budget_path:
            alternatives.append({
                'type': 'budget_friendly',
                'path': budget_path,
                'trade_offs': ['Lower cost', 'May require more self-study', 'Fewer premium resources']
            })
        
        return alternatives
    
    def _generate_fast_path(self, optimal_path: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate a faster version of the optimal path."""
        # Reduce time estimates and focus on essential skills
        fast_path = []
        
        for item in optimal_path:
            fast_item = item.copy()
            fast_item['estimated_time'] = item.get('estimated_time', 0) * 0.7  # 30% faster
            fast_path.append(fast_item)
        
        return fast_path
    
    def _generate_comprehensive_path(self, optimal_path: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate a more comprehensive version of the optimal path."""
        # Add additional skills and resources
        comprehensive_path = optimal_path.copy()
        
        # Add supplementary skills
        # This would typically add related skills that enhance the main path
        
        return comprehensive_path
    
    def _generate_budget_path(self, optimal_path: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate a budget-friendly version of the optimal path."""
        # Focus on free and low-cost resources
        budget_path = []
        
        for item in optimal_path:
            budget_item = item.copy()
            budget_item['cost_optimized'] = True
            budget_path.append(budget_item)
        
        return budget_path 