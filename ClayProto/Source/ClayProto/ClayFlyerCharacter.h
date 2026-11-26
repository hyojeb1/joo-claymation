#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "ClayFlyerCharacter.generated.h"

class UAnimSequenceBase;
class UCameraComponent;
class USpringArmComponent;

UCLASS()
class CLAYPROTO_API AClayFlyerCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AClayFlyerCharacter();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION(BlueprintCallable, Category = "ClayFlyer")
	void SetAutopilot(FVector WorldDirection);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "ClayFlyer")
	TObjectPtr<UAnimSequenceBase> LoopAnimation;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "ClayFlyer")
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "ClayFlyer")
	TObjectPtr<UCameraComponent> FollowCamera;

private:
	FVector KeyboardInput() const;

	FVector Autopilot = FVector::ZeroVector;
};
