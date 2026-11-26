import {Context, util} from '@aws-appsync/utils';
import * as ddb from '@aws-appsync/utils/dynamodb'
import {DynamoDBKey, DynamoDBUpdateInput, operations, RemoveInput} from "@aws-appsync/utils/dynamodb";

interface DeleteFriend extends Record<string, any> {
    toUser: string;
}

interface UserAttribute {
    Name: string,
    Value: string,
}

interface User {
    Username: string,
    Attributes: UserAttribute[],
}

interface DeleteFriend_Stash extends Record<string, any> {
    identityValue: string;
    user: User;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export type DeleteFriendContext<
    TArgs extends Record<string, any> = DeleteFriend,
    TStash extends Record<string, any> = DeleteFriend_Stash,
    TPrev extends Record<string, any> | undefined = Record<string, any>,
    TSource extends Record<string, any> | undefined = Record<string, any>,
    TResult = any,
> = Context<TArgs, TStash, TPrev, TSource, TResult>;

type key = {
    toUser: string;
    fromUser: string;
    friendStatus: string;
    createdAt: number;
    updatedAt: number;
}

export function request(ctx: DeleteFriendContext) {
    const key: DynamoDBKey<key> = {
        toUser: ctx.stash.user.Username,
        fromUser: ctx.stash.identityValue,
    }

    const removeInput: RemoveInput<key> = {
        key: key,
        condition: {
            or: [
                {
                    toUser: {
                        attributeExists: true,
                    }
                },
                {
                    fromUser: {
                        attributeExists: true,
                    }
                }
            ]

        }
    }

    return ddb.remove(
        removeInput
    )
}

export function response(ctx: DeleteFriendContext) {
    if (ctx.error) {
        util.error(ctx.error.message, ctx.error.type)
    } else {
        return ctx.result;
    }
}