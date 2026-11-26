#include "StopMotionClock.h"

#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"

namespace
{
	const TCHAR* StepCollectionPath = TEXT("/Game/ClayLab/Materials/MPC_StopMotion.MPC_StopMotion");
	const FName StepParameter(TEXT("StopMotionStep"));
}

void UStopMotionClock::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	StepCollection = LoadObject<UMaterialParameterCollection>(nullptr, StepCollectionPath);
}

void UStopMotionClock::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	const int32 NewStep = FMath::FloorToInt32(GetWorld()->GetTimeSeconds() * StepsPerSecond);
	if (NewStep == Step || !StepCollection)
	{
		return;
	}
	Step = NewStep;
	UKismetMaterialLibrary::SetScalarParameterValue(this, StepCollection, StepParameter, static_cast<float>(Step));
}

TStatId UStopMotionClock::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UStopMotionClock, STATGROUP_Tickables);
}

bool UStopMotionClock::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}
