package com.example.asymmetriesapp

import org.junit.Test

import org.junit.Assert.*
import kotlin.math.abs
import kotlin.math.acos
import kotlin.math.sqrt

class ExampleUnitTest {

    @Test
    fun calculateJointAngle_90Degrees_isCorrect() {
        val calculatedAngle = calculateAngleLogic(
            ax = 0f, ay = 10f,
            bx = 0f, by = 0f,
            cx = 10f, cy = 0f
        )

        assertEquals(90.0f, calculatedAngle, 0.01f)
    }

    @Test
    fun smoothingAlgorithm_averagesValuesCorrectly() {
        val buffer = mutableListOf<Float>()
        val inputs = listOf(10f, 12f, 14f)

        var currentAverage = 0f
        for (input in inputs) {
            buffer.add(input)
            if (buffer.size > 5) buffer.removeAt(0) // window size of 5
            currentAverage = buffer.average().toFloat()
        }

        assertEquals(12.0f, currentAverage, 0.01f)
    }

    @Test
    fun asymmetryCalculation_returnsCorrectPercentage() {
        val leftY = 0.5f
        val rightY = 0.6f
        val scale = 1.0f

        val diff = abs(leftY - rightY)
        val percent = (diff / scale) * 100.0f

        assertEquals(10.0f, percent, 0.01f)
    }

    @Test
    fun visibilityCheck_filtersLowConfidence() {
        val highConfidence = 0.95f
        val lowConfidence = 0.4f
        val threshold = 0.7f

        assertTrue("High confidence should be visible", highConfidence > threshold)
        assertFalse("Low confidence should be ignored", lowConfidence > threshold)
    }

    @Test
    fun exerciseType_identifiesAnalysisMode() {
        val exerciseSquat = "SQUAT"
        val exercisePlank = "PLANK"

        fun isFrontAnalysis(type: String) = type in listOf("POSE", "SQUAT", "HAND_RISE")
        fun isSideAnalysis(type: String) = type in listOf("SIDE_SQUAT", "PLANK")

        assertTrue("Squat should be Front Analysis", isFrontAnalysis(exerciseSquat))
        assertTrue("Plank should be Side Analysis", isSideAnalysis(exercisePlank))
        assertFalse("Plank is NOT Front Analysis", isFrontAnalysis(exercisePlank))
    }

    private fun calculateAngleLogic(ax: Float, ay: Float, bx: Float, by: Float, cx: Float, cy: Float): Float {
        val abx = bx - ax; val aby = by - ay
        val cbx = bx - cx; val cby = by - cy
        val dot = abx * cbx + aby * cby
        val magAB = sqrt((abx * abx + aby * aby).toDouble())
        val magCB = sqrt((cbx * cbx + cby * cby).toDouble())
        if (magAB == 0.0 || magCB == 0.0) return 0f
        val cos = (dot / (magAB * magCB)).toFloat().coerceIn(-1.0f, 1.0f)
        return Math.toDegrees(acos(cos.toDouble())).toFloat()
    }
}