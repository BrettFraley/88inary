plugins {
    kotlin("multiplatform") version "2.5"
}

repositories {
    mavenCentral()
}

kotlin {
    linuxX64 {
        binaries {
            executable {
                entryPoint = "main"
            }
        }
    }
    sourceSets {
	    commonMain.dependencies{ 
		}	
	}
    
}
