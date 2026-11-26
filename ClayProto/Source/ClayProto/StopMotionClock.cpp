#include "StopMotionClock.h"

#include "Components/SkeletalMeshComponent.h"
#include "EngineUtils.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"

namespace
{
	const TCHAR* StepCollectionPath = TEXT("/Game/ClayLab/Materials/MPC_StopMotion.MPC_StopMotion");
	const FName StepParameter(TEXT("StopMotionStep"));
}

const FName UStopMotionClock::PoseActorTag(TEXT("StopMotion"));

void UStopMotionClock::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	StepCollection = LoadObject<UMaterialParameterCollection>(nullptr, StepCollectionPath);
}

void UStopMotionClock::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	for (TActorIterator<AActor> It(&InWorld); It; ++It)
	{
		if (It->ActorHasTag(PoseActorTag))
		{
			TArray<USkeletalMeshComponent*> Meshes;
			It->GetComponents(Meshes);
			for (USkeletalMeshComponent* Mesh : Meshes)
			{
				RegisterPoseMesh(Mesh);
			}
		}
	}
}

void UStopMotionClock::RegisterPoseMesh(USkeletalMeshComponent* Mesh)
{
	if (!Mesh || PoseMeshes.Contains(Mesh))
	{
		return;
	}
	Mesh->bEnableUpdateRateOptimizations = false;
	Mesh->GlobalAnimRateScale = 0.0f;
	PoseMeshes.Add(Mesh);
}

void UStopMotionClock::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	PendingPoseDelta += DeltaTime;
	const int32 NewStep = FMath::FloorToInt32(GetWorld()->GetTimeSeconds() * StepsPerSecond);
	if (NewStep == Step)
	{
		return;
	}
	Step = NewStep;
	if (StepCollection)
	{
		UKismetMaterialLibrary::SetScalarParameterValue(this, StepCollection, StepParameter, static_cast<float>(Step));
	}
	EvaluatePoses(PendingPoseDelta);
	PendingPoseDelta = 0.0f;
}

void UStopMotionClock::EvaluatePoses(float StepDelta)
{
	PoseMeshes.RemoveAll([](const TWeakObjectPtr<USkeletalMeshComponent>& Mesh) { return !Mesh.IsValid(); });
	for (const TWeakObjectPtr<USkeletalMeshComponent>& Mesh : PoseMeshes)
	{
		Mesh->GlobalAnimRateScale = 1.0f;
		Mesh->TickAnimation(StepDelta, false);
		Mesh->RefreshBoneTransforms();
		Mesh->GlobalAnimRateScale = 0.0f;
	}
}

TStatId UStopMotionClock::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UStopMotionClock, STATGROUP_Tickables);
}

bool UStopMotionClock::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}
