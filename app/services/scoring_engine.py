"""
Scoring engine that orchestrates the complete evaluation process.
Handles criterion extraction, scoring, aggregation, and calibration.
"""

import time
from typing import List, Dict, Any, Tuple
from collections import defaultdict

from app.core.config import config_manager
from app.core.logging import get_logger
from app.models.schemas import CriterionScore, ScoringResult
from app.services.llm_service import llm_service, LLMServiceError

logger = get_logger(__name__)


class ScoringEngineError(Exception):
    """Raised when scoring engine encounters an error."""
    pass


class ScoringEngine:
    """
    Orchestrates the complete resume evaluation process.
    Extracts criteria, scores resume, aggregates results, and applies calibration.
    """
    
    def __init__(self):
        self.weights = config_manager.get_scoring_weights()
        self.calibration_config = config_manager.get_calibration_config()
        logger.info(f"Initialized scoring engine with weights: {self.weights}")
    
    def score_resume(
        self,
        job_description: str,
        resume: str
    ) -> Tuple[ScoringResult, Dict[str, Any]]:
        """
        Complete scoring pipeline: extract criteria, score, and aggregate.
        
        Args:
            job_description: Job description text
            resume: Resume text
        
        Returns:
            Tuple of (ScoringResult, metadata dict)
        
        Raises:
            ScoringEngineError: If scoring fails
        """
        start_time = time.time()
        metadata = {
            'start_time': start_time,
            'llm_calls': 0,
            'total_tokens': 0
        }
        
        try:
            # Step 1: Extract criteria from job description
            logger.info("Step 1: Extracting criteria from job description")
            criteria = llm_service.extract_criteria(job_description)
            metadata['llm_calls'] += 1
            metadata['num_criteria'] = len(criteria)
            
            if not criteria:
                raise ScoringEngineError("No criteria extracted from job description")
            
            logger.info(f"Extracted {len(criteria)} criteria")
            
            # Step 2: Score resume against criteria
            logger.info("Step 2: Scoring resume against criteria")
            criterion_scores = llm_service.score_resume(resume, criteria)
            metadata['llm_calls'] += 1
            
            if len(criterion_scores) != len(criteria):
                logger.warning(
                    f"Score count mismatch: {len(criterion_scores)} scores "
                    f"for {len(criteria)} criteria"
                )
            
            # Step 3: Aggregate scores by category
            logger.info("Step 3: Aggregating scores by category")
            category_scores = self._aggregate_by_category(criterion_scores, criteria)
            
            # Step 4: Calculate overall score with weights
            logger.info("Step 4: Calculating weighted overall score")
            overall_score = self._calculate_overall_score(category_scores)
            
            # Step 5: Apply calibration if enabled
            if self.calibration_config.get('enable_smoothing', True):
                logger.info("Step 5: Applying score calibration")
                overall_score = self._apply_calibration(overall_score)
            
            # Step 6: Generate insights
            logger.info("Step 6: Generating insights")
            strengths, gaps, recommendation = self._generate_insights(
                criterion_scores,
                criteria,
                overall_score
            )
            
            # Create result
            result = ScoringResult(
                overall_score=overall_score,
                criterion_scores=criterion_scores,
                category_scores=category_scores,
                strengths=strengths,
                gaps=gaps,
                recommendation=recommendation
            )
            
            elapsed = time.time() - start_time
            metadata['elapsed_seconds'] = round(elapsed, 2)
            
            logger.info(
                f"Scoring complete: {overall_score:.2f}/100 "
                f"in {elapsed:.2f}s ({metadata['llm_calls']} LLM calls)"
            )
            
            return result, metadata
            
        except LLMServiceError as e:
            logger.error(f"LLM service error during scoring: {e}")
            raise ScoringEngineError(f"LLM service failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error during scoring: {e}", exc_info=True)
            raise ScoringEngineError(f"Scoring failed: {str(e)}")
    
    def _aggregate_by_category(
        self,
        criterion_scores: List[CriterionScore],
        criteria: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Aggregate individual criterion scores by category.
        
        Returns:
            Dict mapping category name to average score (0-10 scale)
        """
        # Map criterion names to categories
        criterion_to_category = {
            c['name']: c['category']
            for c in criteria
        }
        
        # Group scores by category
        category_scores = defaultdict(list)
        for score in criterion_scores:
            category = criterion_to_category.get(score.criterion_name)
            if category:
                category_scores[category].append(score.score)
        
        # Calculate averages
        aggregated = {}
        for category, scores in category_scores.items():
            if scores:
                avg = sum(scores) / len(scores)
                aggregated[category] = round(avg, 2)
            else:
                aggregated[category] = 0.0
        
        # Ensure all categories are present
        for category in self.weights.keys():
            if category not in aggregated:
                aggregated[category] = 0.0
        
        logger.debug(f"Category scores: {aggregated}")
        return aggregated
    
    def _calculate_overall_score(self, category_scores: Dict[str, float]) -> float:
        """
        Calculate weighted overall score from category scores.
        
        Args:
            category_scores: Dict of category -> score (0-10 scale)
        
        Returns:
            Overall score (0-100 scale)
        """
        weighted_sum = 0.0
        total_weight = 0.0
        
        for category, weight in self.weights.items():
            score = category_scores.get(category, 0.0)
            weighted_sum += score * weight
            total_weight += weight
        
        # Normalize to 0-100 scale (category scores are 0-10)
        if total_weight > 0:
            overall = (weighted_sum / total_weight) * 10
        else:
            overall = 0.0
        
        # Ensure within bounds
        overall = max(0.0, min(100.0, overall))
        
        logger.debug(f"Raw overall score: {overall:.2f}")
        return overall
    
    def _apply_calibration(self, score: float) -> float:
        """
        Apply calibration to reduce extreme variations.
        Uses smoothing to bring scores closer to mean.
        
        Args:
            score: Raw score (0-100)
        
        Returns:
            Calibrated score (0-100)
        """
        smoothing_factor = self.calibration_config.get('smoothing_factor', 0.2)
        
        # Smooth towards mean (50)
        mean_score = 50.0
        calibrated = score + smoothing_factor * (mean_score - score)
        
        logger.debug(f"Calibration: {score:.2f} -> {calibrated:.2f}")
        return round(calibrated, 2)
    
    def _generate_insights(
        self,
        criterion_scores: List[CriterionScore],
        criteria: List[Dict[str, Any]],
        overall_score: float
    ) -> Tuple[List[str], List[str], str]:
        """
        Generate strengths, gaps, and recommendation from scores.
        
        Returns:
            Tuple of (strengths, gaps, recommendation)
        """
        # Identify strengths (scores >= 7)
        strengths = []
        for score in criterion_scores:
            if score.score >= 7.0:
                strengths.append(
                    f"{score.criterion_name}: {score.reasoning[:100]}..."
                    if len(score.reasoning) > 100
                    else f"{score.criterion_name}: {score.reasoning}"
                )
        
        # Identify gaps (scores < 5, especially for required criteria)
        criterion_importance = {
            c['name']: c.get('importance', 'preferred')
            for c in criteria
        }
        
        gaps = []
        for score in criterion_scores:
            if score.score < 5.0:
                importance = criterion_importance.get(score.criterion_name, 'preferred')
                prefix = "⚠️ REQUIRED: " if importance == 'required' else ""
                gaps.append(
                    f"{prefix}{score.criterion_name}: {score.reasoning[:100]}..."
                    if len(score.reasoning) > 100
                    else f"{prefix}{score.criterion_name}: {score.reasoning}"
                )
        
        # Limit to top 5 each
        strengths = strengths[:5]
        gaps = gaps[:5]
        
        # Generate recommendation
        if overall_score >= 75:
            recommendation = (
                "Strong Match: This candidate demonstrates strong qualifications "
                "across most criteria. Recommend proceeding to interview."
            )
        elif overall_score >= 60:
            recommendation = (
                "Good Match: This candidate meets many key requirements with some gaps. "
                "Consider for interview if gaps are in non-critical areas."
            )
        elif overall_score >= 45:
            recommendation = (
                "Partial Match: This candidate has some relevant qualifications but "
                "significant gaps in key areas. Proceed with caution."
            )
        else:
            recommendation = (
                "Weak Match: This candidate does not meet most key requirements. "
                "Not recommended unless other factors compensate."
            )
        
        return strengths, gaps, recommendation


# Global scoring engine instance
scoring_engine = ScoringEngine()
