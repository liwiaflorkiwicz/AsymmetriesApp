package com.example.asymmetriesapp

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.rules.ActivityScenarioRule
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.rule.GrantPermissionRule
import kotlinx.coroutines.runBlocking
import org.junit.After

import org.junit.Test
import org.junit.runner.RunWith

import org.junit.Assert.*
import org.junit.Before
import org.junit.Rule
import java.io.File
import java.io.IOException

@RunWith(AndroidJUnit4::class)
class ExampleInstrumentedTest {
    @get:Rule
    val permissionRule: GrantPermissionRule = GrantPermissionRule.grant(android.Manifest.permission.CAMERA)
    @get:Rule
    val activityRule = ActivityScenarioRule(MainActivity::class.java)

    @Test
    fun useAppContext() {
        // Context of the app under test.
        val appContext = InstrumentationRegistry.getInstrumentation().targetContext
        assertEquals("com.example.asymmetriesapp", appContext.packageName)
    }

    @Test
    fun permissions() {
        val appContext = InstrumentationRegistry.getInstrumentation().targetContext
        val permission = android.Manifest.permission.CAMERA
        val permissionStatus = androidx.core.content.ContextCompat.checkSelfPermission(appContext, permission)
        assertEquals(android.content.pm.PackageManager.PERMISSION_GRANTED, permissionStatus)
    }

    @Test
    fun startSavingKeypoints_createsCorrectCsvHeader() {
        val appContext = InstrumentationRegistry.getInstrumentation().targetContext
        val testFile = File(appContext.filesDir, "test_header_generation.csv")

        if (testFile.exists()) testFile.delete()

        val detector = PoseDetectorMediapipe(appContext)

        detector.startSavingKeypoints(testFile, "SQUAT")

        detector.stopSavingKeypoints()

        assertTrue("File should be created", testFile.exists())

        val lines = testFile.readLines()
        assertTrue("File should not be empty", lines.isNotEmpty())

        val header = lines[0]

        assertTrue("Header must start with timestamp", header.startsWith("timestamp,exercise_type,"))

        assertTrue("Header must contain shoulder diff", header.contains("shoulder_height_diff,"))
        assertTrue("Header must contain hip diff", header.contains("hip_height_diff,"))

        assertTrue("Header must contain squat angle", header.contains("squat_angle,"))
        assertTrue("Header must contain plank angle", header.contains("plank_angle,"))

        assertTrue("Header must contain coords", header.contains("left_shoulder_x,left_shoulder_y,"))
        assertTrue("Header must contain coords", header.contains("right_ankle_x,right_ankle_y,"))

        detector.close() // If you have a close method to release MediaPipe
        testFile.delete()
    }

    private lateinit var db: AppDatabase
    private lateinit var dao: ExerciseResultDao

    @Before
    fun createDb() {
        val context = ApplicationProvider.getApplicationContext<Context>()

        db = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java)
            .allowMainThreadQueries() // Allows simple testing without complex coroutine rules
            .build()

        dao = db.exerciseResultDao()
    }

    @After
    @Throws(IOException::class)
    fun closeDb() {
        db.close()
    }

    @Test
    @Throws(Exception::class)
    fun insertAndGetExerciseResult(){
        runBlocking {
            val result = ExerciseResultEntity(
                timestamp = 123456789L,
                exerciseType = "SQUAT",
                csvPath = "/internal/storage/test_file.csv",
                avgAsymmetry = 5.5f,
                maxAsymmetry = 10.2f,
                avgAngle = 85.0f,
                maxAngle = 90.0f
            )

            dao.insertResult(result)

            val allResults = dao.getAllResults()

            assertTrue("Database should contain the inserted item", allResults.isNotEmpty())

            val retrievedItem = allResults[0]
            assertEquals("Exercise type should match", "SQUAT", retrievedItem.exerciseType)
            retrievedItem.avgAsymmetry?.let {
                assertEquals("Asymmetry score should match", 5.5f,
                    it, 0.01f)
            }
        }
    }
}