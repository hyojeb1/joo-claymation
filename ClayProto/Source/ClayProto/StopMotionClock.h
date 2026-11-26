#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "StopMotionClock.generated.h"

class UMaterialParameterCollection;
class USkeletalMeshComponent;

UCLASS()
class CLAYPROTO_API UStopMotionClock : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	static constexpr double StepsPerSecond = 12.0;
	static const FName PoseActorTag;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

	UFUNCTION(BlueprintPure, Category = "StopMotion")
	int32 GetStep() const { return Step; }

	UFUNCTION(BlueprintCallable, Category = "StopMotion")
	void RegisterPoseMesh(USkeletalMeshComponent* Mesh);

private:
	void EvaluatePoses(float StepDelta);

	UPROPERTY()
	TObjectPtr<UMaterialParameterCollection> StepCollection;

	TArray<TWeakObjectPtr<USkeletalMeshComponent>> PoseMeshes;
	float PendingPoseDelta = 0.0f;
	int32 Step = INDEX_NONE;
};
